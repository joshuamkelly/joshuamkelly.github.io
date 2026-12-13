# Original versus enhanced artifact

| Area | Original application | Completed enhancement |
|---|---|---|
| Course storage | Vector of records | One authoritative unordered_map keyed by ID |
| Individual lookup | O(V) linear scan | O(1) average, O(V) worst-case bounded-ID lookup |
| Alphabetical listing | Sort vector on load, then iterate | Sort a separate ID list per request; input order retained |
| Prerequisite lists | Printed without reference validation | Trimmed, deduplicated, and checked against the full catalog |
| Dependency graph | Not traversed | Prerequisite-to-dependent adjacency lists, including isolated vertices |
| Circular dependencies | Not detected | Iterative DFS across all components with closed cycle diagnostics |
| Reload behavior | Clears valid data before reading and can report false success | Candidate committed only after parsing, reference, and cycle validation |
| Completed courses | Unsupported | Case-sensitive ID and prerequisite-consistency validation |
| Available next | Unsupported | Unfinished courses whose direct prerequisites are complete |
| Remaining sequence | Unsupported | Reverse DFS finishing order with completed courses omitted |
| Target planning | Unsupported | Backward prerequisite closure filtered through a valid full order |
| Input handling | Numeric extraction with limited recovery | Whole-line menu validation, trimmed lookup, clean EOF handling |
| Verification | Original baseline compiled and exercised during this project | Reproducible graph, planning, menu, seeded property, and sanitizer checks |

Loading, alphabetical output, individual lookup, prerequisite display, and menu interaction are preserved capabilities. Graph validation and planning are the new functionality. Alphabetical display is not faster than the original post-load iteration. Target-specific planning extends the Module One plan; completed-course eligibility and remaining sequencing fulfill its original planning scope.
