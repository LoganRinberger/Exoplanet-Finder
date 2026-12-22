# Exoplanet Finder — browser verification (2026-12-22 UTC)

**Scope:** Exact standalone HTML replay delivered on December 21, SHA-256 `134464b62c43d93cef627a8dfb6a7f1a1c5bc36a2d74525c7da717ceebd51f9b`. A temporary local preview served a byte-identical copy. No source, project, model, data or GitHub changes. No site deployment.

**Verified in Chrome:** Initial Kepler-10 b result and 0.615 score; Compare displays both 0.615 and 0.635, separate archive labels, model false-alert warning; five-signal choice with no score; catalog-only List with five choices; selecting K00500.01 gives no saved observation and Not scored; Full orbit toggles the graph and axis. No page-origin errors were observed in the browser log (extension metadata errors are unrelated).

**Layout:** Desktop viewport 1363 CSS pixels (1348 content width) displays side-by-side cards with no horizontal overflow. Phone widths of 390 and 320 CSS pixels were tested using separate iframes displaying the exact same file; content widths/scroll widths were equal (375/375 and 305/305 accounting for the desktop scrollbar). Cards stacked and wrapped cleanly. Screenshots captured comparison and narrow chart/text views. This is Chrome responsive layout verification, not a physical iPhone/Safari test.

**Follow-up proposal only:** Increase small chart tick labels at the narrowest width, and show the independent-scale note before the two charts rather than only below each. Each chart currently uses its own scale; the plotted minima are roughly -207 ppm and -16,895 ppm, not fitted transit depths. Preserve both charts' visibility. No changes approved or made.

**Still pending:** Actual local LLM test; live Python dashboard browser end-to-end review; Logan's visual feedback. The one-time December 21 reminder was sent.
