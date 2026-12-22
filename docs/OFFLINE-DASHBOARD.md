# Offline Dashboard

**Approved (2026-12-21 UTC):** Prioritize a more readable dashboard. Defer connecting
Logan's computer and the live local-model test. Do not conflate the dashboard and local LLM.

**Implemented:** A local Python server with a responsive browser interface, a standalone
HTML replay generated from real cached outputs, example controls, direct catalog lookup,
single-signal vetting, readable stopping states, separately labeled catalog/model results,
full-orbit and close-up charts from the scored event, comparison, and expandable provenance.
Neither dashboard mode calls an LLM. Live analysis uses the same cached FITS, preprocessing,
CNN weights, and archive labels as the CLI. Curves are opt-in so the existing CLI is unchanged.
No network request is needed to generate a result. Online evidence links are optional.

**Tested:** `python -m unittest discover -v` — 31 tests passed. The dashboard tests cover
catalog-only listing, KIC ambiguity, exact score replay for both examples, offline cache miss,
CLI compatibility, export, and invalid input. See the bundled test logs for checks of the
browser-facing entry point. This is not a new model evaluation, calibration, discovery, nor
a test of live local LLM inference.

**Still open:** Owner feedback on readability; testing an actual local LLM after the
computer is connected. Neither upstream branch nor project data is changed by the dashboard.

HTTP checks: served the dashboard and checked list, ambiguity, both scored examples, and a cache miss through the local server.
