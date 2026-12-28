# Windows end-to-end verification — December 27, 2026

**Status:** tested on Logan's Windows Vostro laptop; review and GitHub sign-off pending. Approved benchmark base 59b411764ac235c1554d42244083004f37b0149b. No change to scientific weights, thresholds, frozen code or catalog reference files.

## Environment and setup
- Windows AMD64, Python 3.14.0, NumPy 2.5.5, Astropy 8.0.3, Matplotlib 3.11.2, scikit-learn 1.10.0, SciPy 1.18.1.
- Git was not present. Instead, reconstructed the exact private GitHub tree from authorized files and verified all 261 Git blob hashes in two isolated copies, with original bytes/line endings preserved. No system-wide packages, execution-policy changes, or administrative privileges required. Dependencies installed into a separate Python venv.
- The original approved report was restored byte-for-byte after scoring; Windows-generated outputs retained as separate evidence.

## Regression checks
Initial Windows run: 48 of 51 passed; three test-only errors. One test read UTF-8 HTML with Windows CP1252 default; two attempted symbolic links without Windows symlink privilege. Fixed the test reader to use explicit UTF-8 and copied the same FITS bytes instead of symlinking. Re-ran all 51 tests with default Windows encoding: 51 passed in 24.873 seconds. No model or frozen science code changed. Proposed .gitattributes disables Git line-ending conversion so frozen hashes remain verifiable; exact bytes are essential (some reference CSV files use CRLF). Use git clone -c core.autocrlf=false for the existing checkpoint. Node is not installed on this machine; the nine explanation tests previously passed on the cloud. ResourceWarnings for two unclosed test fixture files did not affect results.

## Live dashboard
Ran the existing loopback Python dashboard and used the actual Windows ChatGPT in-app browser. Discovery inferred Kepler-10's 0.83749-day period from observed Q14 data, with rank-one CNN score 0.624; selected result rendered light curve and signal inspector. Known signals displayed Kepler-10 b score 0.615 with separate archive label. Source verification displayed measured Q15 target-pixel images, 73 matched dips, distance 0.12 pixel and explicit experimental warning. Uncached KIC 9715925 correctly returned "Search not run" without a fabricated candidate. HTTP endpoints for known signal, missing signal, absent KIC and precision mode all passed; precision on Kepler-10 recovered 0.8374944540797806 d, hybrid 0.7671721434753566, strict needs_review. Standalone HTML report file URL was blocked by browser policy, so standalone filters were not exercised in Windows UI; cloud Node filter check remains the only test of that standalone report. No mobile/browser compatibility claim beyond this in-app browser.

## Exact saved replay
Reconstructed 34 originally sealed JSON predictions and verified all SHA-256 hashes. Scorer regenerated the same parsed report for every record. This is reproduction of the sealed saved result, not a new detection.

## Genuine fresh search
Created another exact checkout with no prediction files. Downloaded 90 verified public Q13-15 FITS (44,513,280 bytes) against the frozen manifest. Ran the unmodified blind runner and sealed all 34 new prediction records before scoring. All 90 FITS hashes and all 34 new prediction hashes verified. Compared all 88 candidate rows (including below-screen candidates); period and epoch differences exactly 0 days; largest numerical score difference 2.220446049250313e-16. No candidate rank, timing match, screen status, decision or score-cutoff changes. Full parsed results differ at floating-point rounding only; aggregate summary identical. 33 hosts usable; 10/12 planet timings recovered, all first-ranked; hybrid flagged 9/10 matched planets and 1/13 matched negatives (21/23 exact reference classifications correct). These are a cross-platform reproduction of the original cohort, not new independent stars or new accuracy evidence.

## Assets
results/windows_fresh_benchmark.json is the actual new scored report; results/windows_fresh_comparison.json records original vs new summary, 88 candidate comparisons and maximum numeric differences; results/windows_fresh_prediction_freeze.json records new prediction hashes. Initial and post-fix test logs, observation restore/search logs, and actual HTTP results retained in this review. The full observed files and fresh prediction JSON are preserved in the separate local fresh copy; repository uses reproducible manifests and compact evidence, not duplicate raw observations. README and architecture draft reflect the actual workflow; approved previous README is preserved in docs/HISTORICAL-README.md.

## Release boundary
This is a proposed v1.0 review package, not a merged or published release. Maintain main and all prior checkpoints until Logan signs off on documentation and portability changes. The separate PRF experiment remains diagnostic and is not part of the approved benchmark branch. No new classifier or policy is promoted.

## Approval (December 27 EST)
The owner approved publication and merging the tested version into Main, and requested public repository visibility. Redacted only the Windows user-home prefix in published test logs; original private evidence is preserved. No scientific content changed. This is an approved release checkpoint, not a claim of scientific confirmation.
