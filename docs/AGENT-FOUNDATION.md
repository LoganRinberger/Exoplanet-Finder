> **Historical checkpoint only.** December 27: Logan removed the conversational LLM layer from the current project. Prior branches remain preserved; do not follow provider setup instructions for this version. The deterministic known-event vetter remains.

# Agent foundation: offline Kepler replay

**Implemented and tested:** The command resolves an exact name, KOI or KIC against the saved catalog; calls the existing known-event analysis; and returns JSON with a tool trace. The archive disposition is separate from the uncalibrated model score. No network, API key, LLM, retraining, or change to the original classifier is needed at runtime. Setup is in the [README](../README.md).

```powershell
python vet_signal.py "Kepler-10 b"
python vet_signal.py K01177.01
python vet_signal.py K00831.01
python vet_signal.py "KIC 4852528"
python -m unittest -v
```

| Replay | Archive snapshot | CNN score / outcome |
| --- | --- | --- |
| Kepler-10 b | Confirmed | 0.615 |
| K01177.01 | Stellar-eclipse false positive | 0.635 |
| K00831.01 | Catalog record present | FITS absent from local cache; no score |
| KIC 4852528 | Multiple signals | Returns five choices; no score |

The eclipse scores higher than the confirmed planet. These two scores make the distinction between archive evidence and a model guess visible, and are not a fresh scientific benchmark. No local file does not imply no MAST observation exists. The replay uses actual bundled Kepler data, and does not search blindly or confirm a planet.

**Successor:** The [optional LLM router](AGENT-ROUTER.md) keeps this command as its baseline. Live archive lookup and evidence plots are separate proposals.
