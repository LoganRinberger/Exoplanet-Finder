"""One model-selected, read-only action over the known-transit vetter."""
import argparse
import csv
import json
import os
from pathlib import Path
from http.client import HTTPConnection, HTTPException
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from vet_signal import LIMIT, report, select_signal

ENDPOINT = "https://api.openai.com/v1/responses"
DEFAULT_MODEL = "gpt-4.1-mini"
OLLAMA_MODEL = "qwen3:4b"
INSTRUCTIONS = (
    "Choose exactly one action. Use catalog_lookup if the user wants to list or "
    "look up known signals, especially if they say not to score. Use vet_known_signal "
    "if they explicitly want to inspect, vet, or score a known signal (including by "
    "host ID); Python checks for multiple matches and never guesses. If asked for "
    "discovery, blind period search, other operations, or if no target is supplied, "
    "use no_action. Copy the exact target from the user request. Do not alter, "
    "invent, or infer identifiers. If multiple targets are requested, use no_action."
)


def function(name, description, field, schema):
    return {
        "type": "function", "name": name, "description": description, "strict": True,
        "parameters": {"type": "object", "properties": {field: schema},
                       "required": [field], "additionalProperties": False},
    }


TOOLS = [
    function("catalog_lookup", "List matches without reading FITS or scoring.",
             "query", {"type": "string"}),
    function("vet_known_signal", "Vet a known signal or ask for an exact KOI if ambiguous.",
             "query", {"type": "string"}),
    function("no_action", "No supported action or no single target provided.",
             "reason", {"type": "string",
                        "enum": ["unsupported", "needs_target"]}),
]


class RouterError(Exception):
    """The provider could not return a usable routing response."""


def choose(prompt, model, api_key):
    """Send only the request text and tool definitions, not project observations."""
    payload = {
        "model": model, "instructions": INSTRUCTIONS, "input": prompt, "tools": TOOLS,
        "tool_choice": "required", "parallel_tool_calls": False,
        "store": False, "max_output_tokens": 256,
    }
    req = Request(ENDPOINT, data=json.dumps(payload).encode(), headers={
        "Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
    })
    try:
        with urlopen(req, timeout=25) as response:
            data = json.load(response)
    except HTTPError as error:
        raise RouterError(f"OpenAI API returned HTTP {error.code}.") from None
    except (URLError, OSError, ValueError):
        raise RouterError("OpenAI API unavailable or returned invalid JSON.") from None
    if (not isinstance(data, dict) or data.get("status") != "completed"
            or not isinstance(data.get("output"), list)):
        raise RouterError("OpenAI did not return a completed routing response.")
    return [item for item in data["output"]
            if isinstance(item, dict) and item.get("type") == "function_call"]


def choose_ollama(prompt, model):
    """Ask a loopback-only Ollama server for a single tool choice."""
    # Use a local model, not Ollama's hosted model tags.
    if "cloud" in model.casefold():
        raise RouterError("Use a downloaded local model, not an Ollama cloud model.")
    payload = {
        "model": model, "stream": False, "think": False,
        "messages": [{"role": "system", "content": INSTRUCTIONS},
                     {"role": "user", "content": prompt}],
        "tools": [{"type": "function", "function": {
            k: tool[k] for k in ("name", "description", "parameters")
        }} for tool in TOOLS],
        "options": {"temperature": 0, "num_predict": 256},
    }
    # No proxy, redirects, or authentication header for the loopback request.
    connection = HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        connection.request("POST", "/api/chat", json.dumps(payload).encode(),
                           {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            hint = " Check that the model is pulled." if response.status == 404 else ""
            raise RouterError(f"Ollama returned HTTP {response.status}.{hint}")
        data = json.loads(response.read(1024 * 1024))
    except (OSError, HTTPException, ValueError):
        raise RouterError("Local Ollama unavailable or returned invalid JSON.") from None
    finally:
        connection.close()
    if (not isinstance(data, dict) or data.get("done") is not True
            or not isinstance(data.get("message"), dict)):
        raise RouterError("Ollama did not return a completed routing response.")
    calls = data["message"].get("tool_calls", [])
    if not isinstance(calls, list):
        raise RouterError("Ollama returned a malformed tool list.")
    # Convert native Ollama function calls into the common dispatcher format.
    normalized = []
    for call in calls:
        function_call = call.get("function") if isinstance(call, dict) else None
        if not isinstance(function_call, dict):
            raise RouterError("Ollama returned a malformed tool call.")
        normalized.append({"name": function_call.get("name"),
                           "arguments": json.dumps(function_call.get("arguments"))})
    return normalized


def run(prompt, choose_action, cache=Path("cache"), weights=Path("results/transit_cnn.npz"),
        lookup_only=False):
    """Validate the model's choice, then let Python execute and report the evidence."""
    result = {"selected_tool": None, "executed_tools": [], "score": None, "scope": LIMIT}
    try:
        calls = choose_action(prompt)
    except RouterError as error:
        return {**result, "status": "router_unavailable", "detail": str(error)}
    if not isinstance(calls, list) or len(calls) != 1 or not isinstance(calls[0], dict):
        return {**result, "status": "invalid_route"}
    call = calls[0]
    name = call.get("name")
    if name not in ("catalog_lookup", "vet_known_signal", "no_action"):
        return {**result, "status": "invalid_route"}
    result["selected_tool"] = name
    try:
        args = json.loads(call["arguments"])
    except (KeyError, TypeError, ValueError):
        return {**result, "status": "invalid_route"}
    if not isinstance(args, dict):
        return {**result, "status": "invalid_route"}
    if name == "no_action":
        if set(args) != {"reason"} or args["reason"] not in ("unsupported", "needs_target"):
            return {**result, "status": "invalid_route"}
        return {**result, "status": args["reason"], "detail": (
            "Provide one Kepler name, KOI, or KIC ID." if args["reason"] == "needs_target"
            else "Only catalog lookup and vetting of already-known events are supported."
        )}

    query = args.get("query")
    if set(args) != {"query"} or not isinstance(query, str) or not query.strip():
        return {**result, "status": "invalid_route"}
    query = " ".join(query.split())
    # Do not allow an invented ID or partial ID to trigger a tool call.
    pattern = r"(?<![\w.])" + re.escape(query.casefold()) + r"(?!\w|\.\d)"
    if not re.search(pattern, " ".join(prompt.casefold().split())):
        return {**result, "status": "invalid_route"}
    if name == "vet_known_signal":
        if lookup_only:
            return {**result, "status": "blocked_by_lookup_only"}
        outcome = report(query, cache, weights)
        if outcome["status"] == "ambiguous":
            outcome["detail"] = "Which signal should I vet? Provide one of the listed KOIs."
        return {**result, **outcome, "executed_tools": [name]}

    result["executed_tools"].append(name)
    try:
        matches = select_signal(query, cache)
    except (OSError, ValueError, KeyError, csv.Error):
        return {**result, "status": "catalog_unavailable"}
    summaries = [
        {"koi": row["kepoi_name"], "name": row["kepler_name"] or None,
         "disposition": row["koi_disposition"] or None, "snapshot": snapshot}
        for row, snapshot in matches
    ]
    return {**result, "status": "listed" if matches else "not_in_snapshot",
            "query": query, "matches": summaries}


def main(argv=None, choose_action=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="Natural-language request sent only to the chosen provider")
    parser.add_argument("--provider", choices=("openai", "ollama"), default="openai")
    parser.add_argument("--model", help="Override the selected provider’s default model")
    parser.add_argument("--cache", type=Path, default=Path("cache"))
    parser.add_argument("--weights", type=Path, default=Path("results/transit_cnn.npz"))
    parser.add_argument("--lookup-only", action="store_true", help="Never run the vetting tool")
    args = parser.parse_args(argv)
    if choose_action is None:
        if args.provider == "ollama":
            model = args.model or OLLAMA_MODEL
            choose_action = lambda prompt: choose_ollama(prompt, model)
        else:
            key = os.getenv("OPENAI_API_KEY")
            if not key:
                parser.error("Set OPENAI_API_KEY or choose --provider ollama.")
            model = args.model or os.getenv("EXOPLANET_ROUTER_MODEL") or DEFAULT_MODEL
            choose_action = lambda prompt: choose(prompt, model, key)
    result = run(args.request, choose_action, args.cache, args.weights, args.lookup_only)
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result["status"] in ("listed", "scored") else 2


if __name__ == "__main__":
    raise SystemExit(main())
