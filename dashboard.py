"""Run the cached Kepler dashboard on this computer only."""
import argparse
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import csv
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from vet_signal import report, select_signal

ROOT = Path(__file__).resolve().parent
EXAMPLES = ("Kepler-10 b", "K01177.01", "KIC 4852528", "K00831.01")
PAGE = ROOT / "web/dashboard.html"
SEARCH_EXAMPLES = ("11904151", "3547091", "5773121", "11754553", "7097965",
                   "3337351", "9049673", "10232123")


def page_with_pixels():
    """Embed only the saved real-data comparisons; no network/model calls."""
    text = PAGE.read_text(encoding="utf-8")
    snapshot = ROOT / "results/pixel_replay.json"
    if snapshot.exists():
        data = json.dumps(json.loads(snapshot.read_text()),allow_nan=False,separators=(",",":")).replace("<","\\u003c")
        text = text.replace('<script id="pixel-replay" type="application/json">null</script>',
                            '<script id="pixel-replay" type="application/json">'+data+'</script>')
    return text

def analyze(action, query, cache=ROOT / "cache", weights=ROOT / "results/transit_cnn.npz"):
    query = query.strip()
    if not query or len(query) > 100 or action not in {"list", "vet", "search", "multi", "precision"}:
        raise ValueError("Enter a target name, KOI or KIC ID (up to 100 characters).")
    if action == "precision":
        from precision_search import search
        return search(query, cache, include_series=True)
    if action == "multi":
        from multiquarter import search
        return search(query, cache, ROOT / "results/multiquarter_cnn.npz", include_series=True)
    if action == "search":
        from search_transits import search
        return search(query, cache, weights, include_series=True)
    if action == "vet":
        return report(query, cache, weights, include_curves=True)
    try:
        matches = select_signal(query, cache)
    except (OSError, ValueError, KeyError, csv.Error):
        return {"status": "catalog_unavailable", "query": query, "score": None}
    return {"status": "listed" if matches else "not_in_snapshot", "query": query,
            "matches": [r["kepoi_name"] for r, _ in matches], "score": None}


def export_replay(path):
    """Make a portable, browser-only replay. Never implies a fresh score."""
    host_signals = analyze("list", "KIC 4852528")["matches"]
    snapshot = {q: {a: analyze(a, q) for a in ("list", "vet")}
                for q in (*EXAMPLES, *host_signals)}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as pool:
        scans = list(pool.map(lambda k: analyze("search",k), SEARCH_EXAMPLES))
    snapshot["__blind__"] = dict(zip(SEARCH_EXAMPLES, scans))
    text = json.dumps(snapshot, allow_nan=False).replace("<", "\\u003c")
    path.write_text(page_with_pixels().replace(
        '<script id="replay" type="application/json">null</script>',
        f'<script id="replay" type="application/json">{text}</script>'), encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, port, **kwargs):
        self.allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        super().__init__(*args, **kwargs)

    def respond(self, status, content, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.headers.get("Host") not in self.allowed_hosts:
            return self.send_error(403)
        url = urlsplit(self.path)
        if url.path == "/":
            return self.respond(200, page_with_pixels().encode("utf-8"), "text/html; charset=utf-8")
        if url.path != "/api/run":
            return self.send_error(404)
        try:
            args = parse_qs(url.query, max_num_fields=2)
            result = analyze(args.get("action", [""])[0], args.get("q", [""])[0])
            payload = json.dumps(result, allow_nan=False).encode()
        except ValueError as exc:
            return self.respond(400, json.dumps({"detail":str(exc)}).encode(), "application/json")
        return self.respond(200, payload, "application/json")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--export-replay", type=Path)
    args = ap.parse_args()
    if args.export_replay:
        export_replay(args.export_replay)
        return
    if not 1 <= args.port <= 65535:
        ap.error("port must be 1–65535")
    with ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, port=args.port)) as server:
        print(f"Open http://127.0.0.1:{args.port} (Ctrl+C to stop)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
