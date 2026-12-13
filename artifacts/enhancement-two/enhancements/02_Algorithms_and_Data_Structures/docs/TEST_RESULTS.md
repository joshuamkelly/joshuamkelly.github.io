# Executed verification results

## Environment and commands

Executed on November 22, 2026, on the user's Mac. Homebrew Clang 23.1.2, target arm64-apple-darwin25.6.0; C++17; -Wall -Wextra -Wpedantic. Sanitizer builds add -fsanitize=address,undefined -fno-omit-frame-pointer -g. Tests use assertions with no NDEBUG definition and Python 3 standard-library runners. All results below were executed, not inferred from source inspection.

Run python3 tests/verify_final.py from the enhanced directory. Exact commands and output are preserved in timestamped final_verification logs. Tests use temporary directories for builds and generated inputs. Original source SHA256 is checked by the catalog, menu, and cycle suites.

## Results

| Suite | Executed scope | Result |
|---|---|---|
| Integrated supplied reference assertions | 36 assertions, including cycle witnesses, completed sets, recommendations, target plans, and a 10,000-vertex chain and cycle | Passed under ASan and UBSan |
| Seeded graph property checks | 100 deterministic DAG scenarios, every target in each graph, repeatability, independent closure oracle, ordering and membership checks, cycle witnesses; plus empty graph | Passed under ASan and UBSan |
| New planning menu | 22 scenarios, including Module One sample outcomes, malformed completed inputs, local request state, target behavior, EOF, and a 10,000-course target plan | Passed under ASan and UBSan |
| Existing menu and CSV regressions | 23 scenarios | Passed; also independently run under ASan and UBSan |
| Catalog and graph contracts | 9 grouped checks, including failed reload after a successful load | Passed with strict flags |
| Cycle-load contracts | 5 valid and 5 cyclic catalogs | Passed under ASan and UBSan |

No warnings, compiler errors, sanitizer diagnostics, failed tests, or skipped cases occurred in the final suites. Grouped scenarios and individual assertions are different counting units and are not summed into a misleading total.

## Coverage

The original eight-course CSV loads and retains exact course data, input order, and graph edges. Alphabetical output is correct. Validation covers whitespace and CRLF, trailing versus intermediate empty fields, missing IDs and names, duplicate courses and prerequisites, unknown references, forward references, unreadable missing paths, blank files, and quoted-field rejection. Menu checks cover missing and unknown courses, invalid numeric selections, extra tokens, overflow, and end-of-input.

Graphs include isolated vertices, chains, shared prerequisites, diamonds, disconnected components, self-cycles, two-course cycles, longer cycles, and cycles with dependent tails. Cycle witnesses are checked for closure and actual edges. Valid topological and target plans are checked for unique membership and prerequisite-before-dependent positions rather than one arbitrarily selected order. Repeatability is checked separately.

Completed-course checks include blank input, valid prerequisites in a different input order, duplicates, unknown IDs, case mismatch, empty fields, trailing commas, and inconsistent completed prerequisites. Results exclude completed courses; completed targets need no additional courses; unrelated components do not appear in target plans.

## Historical records and limitations

The earlier first-pass harness had directory-behavior and generated-filename failures, plus an intermediate Python syntax error; these were corrected without changing the supplied loader. The Stage Two cycle checks failed before cycle validation existed. Those are preserved development records, not failures hidden from the final result. Historical source, received files, scaffolds, superseded tests, and earlier logs remain in the working directory and are excluded from the submission archive where they would confuse the current build.

A genuine mid-file I/O failure and permission-denied path were not separately induced. Resource exhaustion, adversarial hash collisions, every possible CSV input, and semester-scheduling constraints were not tested. Supplied helpers assume the loader's structural invariants. Quoted CSV is intentionally unsupported. No performance benchmark was conducted. Passing the 10,000-course tests establishes behavior on that dataset, not a universal size limit or measured speedup.

Original source checksum remains ca5cd7f9ec1661ee024be1b7893a797210b75b544e7bd72e4d3d14a886fcb8d6. The original CSV is copied byte for byte. Module Three was not edited. No repository, portfolio site, or Brightspace submission was changed.
