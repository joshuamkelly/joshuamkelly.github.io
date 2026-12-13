# Algorithmic complexity and design trade-offs

## Notation and assumptions

V is the number of courses, E the number of distinct prerequisite relationships, B the course-file byte count, and L the maximum identifier length. P counts all prerequisite occurrences, including duplicates. K is the number of distinct completed IDs; Q counts completed-input occurrences; Bc is that input's byte count; Ec is the number of prerequisite links of completed courses. Vt and Et describe the target prerequisite closure. Structural space counts container elements; string bytes and output text must also be accounted for.

Expected bounds assume ordinary hash distribution and bounded identifier lengths. A string hash processes identifier characters, and equality and alphabetical comparisons can examine up to L characters. Collision-heavy hash operations can scan an entire table. Reserving a table does not guarantee constant-time lookup.

## Original implementation

The original uses vector<Course>. Individual lookup scans up to V records: O(V) bounded-ID comparisons, O(VL) character work, and O(1) auxiliary space. CSV parsing is O(B) plus stored records and prerequisite tokens. It sorts on each load using O(V log V) comparisons; typical std::sort implementations use O(log V) stack space, although that auxiliary bound is not a universal standard-library guarantee. Subsequent listing iterates in O(V) time plus output bytes. It does not validate graph references or cycles.

## Enhanced operations

| Operation | Expected bounded-ID time | Auxiliary structural storage |
|---|---|---|
| Individual map lookup | O(1); O(V) worst case | O(1), excluding input string |
| Parse course records and deduplicate prerequisites | O(B + V + P) | O(V + E) candidate plus current record, deduplication set, and warnings |
| Validate references and build adjacency lists | O(V + E) | O(V + E) new graph |
| Iterative DFS, cycle detection, and reversal | O(V + E) | O(V) states, frames, order, and cycle witness |
| Parse and validate completed courses | O(Bc + Q + K + Ec) | O(K), plus input and diagnostic bytes |
| Available-next courses | O(V + E) | O(V) returned IDs |
| Filter an existing order to remaining courses | O(V) | O(V) returned IDs |
| Target closure and filter an existing full order | O(Vt + Et + V) | O(Vt) closure and stack, plus plan |
| Alphabetical listing | O(V log V) comparisons and expected O(V) map retrievals | O(V) copied IDs |

Printing adds output-character costs. Structural O(V + E) graph storage is in addition to the Course prerequisite lists, course records, hash buckets, and input-order identifiers. Both edge directions are retained deliberately: dependent lists support forward DFS, and prerequisite lists support backward target traversal. Each individual list has unique edges; Course objects are not duplicated in graph entries.

## Hash and string worst cases

Map lookup can require O(VL) character work. Alphabetical listing can degrade to O(L * (V log V + V^2)) because each sorted identifier is looked up in the map. The original's O(V) post-load listing is therefore cheaper than this implementation's repeated sorting; this is a simplicity trade-off.

For record i, let Pi count prerequisite occurrences and Ui distinct prerequisite identifiers. Before reference validation, Ui can exceed V. A conservative collision-heavy first-pass bound is O(B + L * (V^2 + sum(Pi * Ui))). Repeated fields still cost parsing time and may produce warning text even if E is small.

Graph construction and DFS use hash tables for IDs and states. Their collision-heavy upper bound is O(L * V * (V + E)). DFS scans the active stack only once when it reports the first cycle, adding O(V) identifier comparisons, not O(V) per edge. Reversal is O(V). The implementation returns the first deterministic cycle, not all cycles.

Completed parsing can degrade to O(Bc + L * (Q*V + Q*K + K*V + Ec*K)) from catalog lookups, set insertion, and prerequisite membership checks. Available-next traversal can similarly degrade to O(L * (V*K + V^2 + E*K)). Remaining filtering can degrade to O(L * V*K). These are conservative bounds, not measured runtimes.

Target traversal performs catalog lookups and inserts into a closure set. A conservative bound is O(L * (Vt*V + Et*Vt + V*(Vt + K))), plus input and output bytes. The completed-target fast path returns immediately after validating target existence and membership. Target planning receives a full topological order, so an isolated target does not make the entire menu request subgraph-only.

## Whole operations and memory

Loading includes parsing, reference validation, graph construction, and DFS before commit. Its expected time is O(B + V + P + E), plus destruction of the old catalog after swaps. Both old and candidate catalogs coexist: O(Vold + Eold + Vnew + Enew) structural memory, plus all string contents, parsing buffers, warnings, and DFS storage. Swaps with these default allocators are constant-time, but destruction is additional work proportional to stored contents.

Menu option 4 parses completed input, recomputes a full topological order, scans eligibility, and filters remaining IDs. Expected total: O(Bc + Q + K + Ec + V + E). Option 5 also computes the full order, then traverses the target closure and filters it. Its expected total is O(Bc + Q + K + Ec + V + E + Vt + Et), which is O(Bc + Q + K + Ec + V + E) for a valid catalog. Both use O(V + E) existing graph storage and O(V + K) additional structural memory, excluding strings and output.

## Design choices

Hash maps improve expected individual lookup compared with a vector scan but add buckets and allocation overhead. Adjacency lists store only existing relationships; an adjacency matrix requires O(V^2) entries. Explicit DFS frames avoid recursive call-stack depth limits while storing the same traversal state in O(V) memory. Input-order vectors make traversal deterministic without sorting graph roots or neighbors. The resulting order is valid, not necessarily alphabetical or lexicographically smallest.

Recomputing topological order for planning requests avoids cache invalidation after reloads but repeats O(V + E) expected work. Filtering that order simplifies target-plan correctness at the cost of scanning unrelated identifiers. Completed inputs remain local to requests, avoiding stale selections after a catalog replacement. Temporary loading uses extra memory to preserve valid state on failure.

The executed 10,000-course traversal and target-plan checks demonstrate correctness on those inputs. They are not benchmarks, an asymptotic proof, or a guarantee about unlimited catalog sizes. No measured speedup is claimed.
