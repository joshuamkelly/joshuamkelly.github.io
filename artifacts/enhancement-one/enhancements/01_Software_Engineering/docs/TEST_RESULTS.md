# Verification results

Verified November 15, 2026, on macOS with Python 3.10.13. The recorded complete run finished with **62 passed, 1 skipped, 4 warnings**. See `pytest-results.txt` for the actual output. A separate check after extracting the ZIP passed all 61 non-browser tests, with the browser and live database tests explicitly skipped in that archive check.

## Test levels

- 61 automated tests passed across domain rules, synthetic repository data, mocked MongoDB access, component generation, HTTP callback dispatch, and original-query regression.
- 1 browser end-to-end test passed against the running local Dash app using synthetic data. It contains multiple interaction assertions, not multiple independently counted tests.
- 1 live MongoDB integration test was skipped because no test connection was configured. A separate localhost MongoDB ping attempt failed. No live database retrieval, account privilege, or production dataset compatibility is claimed.

## Verified behavior

The browser test exercised empty Add, two animals with the same breed, duplicate rejection, selecting after sorting, map marker and popup identity, native text filtering, blocked hidden selection, filtered chart count, no-match map state, all three rescue presets, Reset, column highlighting, missing attributes and coordinates, persistence after page reload, separate browser sessions, removal, repeated empty removal, clearing, and selection on the second native table page. No JavaScript page errors were observed in that workflow.

The isolated tests cover age-range boundaries, wrong type/sex/breed, malformed categories, invalid or stale identifiers, tampered session state, maximum shortlist size, deleted records, nonfinite coordinates, missing attributes, zero values, failed database reads and permissions, invalid connection configuration, connection reuse and closure, safe errors, trusted comparison attributes, and empty database results.

Five regression cases extract only the original notebook's rescue query functions and compare their query dictionaries against the enhanced functions. All, Water, Mountain, Disaster, and Reset queries matched exactly. The original notebook was not run end to end because its database and referenced logo are unavailable.

`demo-comparison.png` records the running app with two synthetic animals of the same breed and different ages. During capture, 14 map tile images had loaded. This demonstrates the local rendering path, not guaranteed external tile availability.

## Development observations

Early browser test attempts required narrower selectors for the table filter and column checkbox, a wait for Add to complete before reloading, and selection of the removal dropdown option by its option role. These were test-harness corrections. The final workflow passed. Stable identity and separation of comparison logic were design considerations implemented initially, not documented application defects that required repeated repair.

The four warnings are upstream notices: one Dash pytest plugin deprecation and three DataTable deprecation notices from app layout construction. They did not fail the tests. Dependencies are pinned to the versions used for verification. A future major Dash upgrade needs review because DataTable is scheduled for removal.

## Outstanding checks

1. Run the opt-in integration test against a known, nonempty MongoDB test collection with authorized read-only credentials.
3. Obtain reviewer feedback if completing the Module One Outcome 1 evidence plan. No instructor or external comparison-workflow review has occurred.
4. Supply the original Grazioso Salvare logo if exact branding is required. The original notebook refers to that image, but the supplied artifact and original ZIP omit it.

Performance benchmarking, server-side pagination, aggregation, and index optimization are intentionally outside this milestone. No performance improvement is claimed.
