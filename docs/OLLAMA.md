> **Historical checkpoint only.** December 27: Logan removed the conversational LLM layer from the current project. Prior branches remain preserved; do not follow provider setup instructions for this version. The deterministic known-event vetter remains.

# Run the tool selector locally with Ollama

1. Install [Ollama](https://ollama.com/download) and make sure it is running. Pull `qwen3:4b` once (about 2.5 GB). The download needs internet access; subsequent local inference does not require an OpenAI key. Use a locally downloaded model and disable Ollama cloud features if you want local-only inference.
2. From the repository root on this branch, with the project's Python dependencies installed, run:

```powershell
ollama pull qwen3:4b
python agent_route.py --provider ollama "List KIC 4852528 signals; don't score."
python agent_route.py --provider ollama "Vet KIC 4852528."
```

The first should return `listed` and five matches without a CNN score. The second should return `ambiguous` with five choices and stop before opening FITS. Check both `selected_tool` and `executed_tools`. In lookup-only sessions, you can add `--lookup-only` to hard-block vetting even if the model incorrectly selects it. Use `--model` for another installed model that supports [tool calling](https://docs.ollama.com/capabilities/tool-calling).

Ollama mode talks directly to `127.0.0.1:11434/api/chat`, sends no OpenAI key, and never falls back to OpenAI. The model receives only the prompt and tool definitions, not the resulting Kepler evidence. This is not a chat about the data yet. No classifier changes.

**Verification:** 25 unit tests passed. An actual loopback HTTP test with a fixture server exercised the two commands against the saved catalog: both returned five choices, neither scored, and the ambiguous vet trace contained only catalog lookup. The cloud Ollama download did not finish; these results verify the adapter and tool execution, not a real local model’s choices yet.
