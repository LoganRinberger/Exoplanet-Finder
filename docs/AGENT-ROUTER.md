> **Historical checkpoint only.** December 27: Logan removed the conversational LLM layer from the current project. Prior branches remain preserved; do not follow provider setup instructions for this version. The deterministic known-event vetter remains.

# Optional model tool selection

## What the model does

`agent_route.py` sends your request and three tool definitions to the OpenAI Responses API. The model chooses `catalog_lookup`, `vet_known_signal`, or `no_action`. Python checks the choice, runs at most one selected tool, and prints the result. No catalog rows, FITS files, model weights, scores, or tool results are sent to the model; don't include secrets in the request. No live archive downloads, free-form conclusions, or blind period search. The original `vet_signal.py` remains unchanged and offline.

`selected_tool` records the requested action. `executed_tools` records what Python actually ran. For a vetting action, `trace` shows whether catalog lookup, local FITS preparation, and CNN scoring happened. With `--lookup-only`, a vetting choice is blocked before execution. Without it, lookup versus vet is a model decision, not a guarantee. Python always stops an ambiguous vet before opening a FITS file.

## Try it from the repository root

Install the existing dependencies and set `OPENAI_API_KEY` locally for the live command. Don't paste your key into chat or commit it. The default is `gpt-4.1-mini`; use `--model` to choose another compatible model available to your account. Live calls use your API account and may incur charges.

```powershell
python -m unittest -v
python agent_route.py "List KIC 4852528 signals; don't score."
python agent_route.py "Vet KIC 4852528."
python agent_route.py "Vet K01177.01."
python agent_route.py "Vet K00831.01."
python agent_route.py "Search blindly for an undiscovered planet."
python vet_signal.py "KIC 4852528"
```

For lookup with a hard no-scoring boundary, add `--lookup-only` to the list command. The exit code is 0 for a list or a score; all other outcomes are 2, including clarification.

| Input | Expected Python result if routed correctly |
| --- | --- |
| List KIC 4852528, no scoring | `listed`, five matches, null score, catalog lookup only |
| Vet KIC 4852528 | `ambiguous`, asks which KOI, five matches, no FITS read or score |
| Vet K01177.01 | `scored`, archive stellar-eclipse false positive, score about 0.635397 |
| Vet K00831.01 | `missing_local_fits`, no download or score; MAST availability not checked |
| Blind search | `unsupported`, zero tools executed |
| Fixed CLI on KIC 4852528 | `ambiguous`, five matches, null score; CLI does not distinguish lookup intent |

**Verified offline:** 20 tests passed (nine router tests plus eleven baseline tests). Mocked function calls exercise the actual Python tools and bundled data, including the original eclipse score. The API adapter was tested against mocked HTTP responses through the CLI; the five live model choices above have not been measured. These are routing examples, not a new scientific benchmark. The tool's score remains uncalibrated.

An optional [Ollama backend](OLLAMA.md) uses the same read-only dispatcher without an OpenAI key.
