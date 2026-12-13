# Course Adviser with prerequisite planning

This C++17 console application enhances the original CS 300 Course Adviser with hash-based lookup, validated prerequisite relationships, cycle detection, and dependency-aware course planning. It preserves CSV loading, alphabetical course listings, individual lookup, and prerequisite display.

## Build and run

From this directory:

    clang++ -std=c++17 -Wall -Wextra -Wpedantic ProjectTwo.cpp -o /tmp/cs499_adviser
    /tmp/cs499_adviser

The application uses the C++ standard library only. course_planning.hpp is included after the Course structure and trim helper in ProjectTwo.cpp; it is not a standalone header. Python 3 is needed only for the verification scripts.

## Menu

1. Load Data Structure: enter a CSV path, such as data/courses.csv.
2. Print Course List: display the catalog alphabetically.
3. Print Course: enter an exact course ID to see its name and prerequisites.
4. Available Courses and Remaining Sequence: enter completed IDs separated by commas, or a blank line for none.
5. Target Course Plan: enter a target ID, then completed IDs.
9. Exit.

For example, load data/courses.csv and use option 4 with CSCI100. MATH201 and CSCI101 are available next. CSCI300 does not become available until CSCI200 and MATH201, together with their prerequisites, are complete. Option 5 with target CSCI300 and no completed courses includes CSCI100, CSCI101, CSCI200, MATH201, and CSCI300 in a valid prerequisite-first sequence.

Completed IDs are validated for existence and prerequisite consistency. Repeated IDs are deduplicated. Blank input means none; empty fields such as A,,B or A, are rejected. Completed information is local to each request. A completed target needs no additional courses. Available-next results follow file order. Sequences follow deterministic reverse DFS finishing order; they need not be alphabetical or the only valid order.

These are dependency sequences, not semester schedules. They do not account for credit limits, course offerings, degree requirements, or transfer-credit exceptions.

## CSV rules

Each unquoted record contains a course ID, course name, and zero or more prerequisite IDs. Fields are trimmed; internal name spaces and identifier case remain unchanged. Blank lines and empty trailing prerequisite fields are ignored. Missing IDs or names, duplicate IDs, intermediate empty prerequisite fields, quoted fields, nonexistent prerequisite references, and cyclic dependencies reject the candidate catalog. Repeated prerequisites produce warnings and retain the first occurrence. Prerequisites may appear later in the file.

Every course gets a graph vertex. Edges point from prerequisite to dependent. Errors identify affected lines or course IDs; cycle diagnostics report a complete closed path. Any rejected load preserves the previous catalog and ready state. Only a fully validated candidate is committed.

## Verify

    python3 tests/verify_final.py

This runs strict builds, sanitized algorithm and planning-menu tests, seeded property checks, and the catalog, existing-menu, and cycle suites. It requires a compiler supporting AddressSanitizer and UndefinedBehaviorSanitizer. For smaller checks:

    python3 tests/verify_catalog.py
    python3 tests/verify_menu.py
    python3 tests/verify_menu.py --sanitize
    python3 tests/verify_cycle_load_contract.py

Tests generate executables and temporary data outside the source tree and retain timestamped logs in docs. Historical first-pass and Stage Two scripts in the working directory target superseded contracts and are not current regression commands; they are excluded from the final technical archive.

## Design and evidence

- docs/COMPLEXITY.md: actual operation costs and trade-offs.
- docs/TEST_RESULTS.md: executed checks, environment, limitations, and historical failures.
- docs/ORIGINAL_VERSUS_ENHANCED.md: accurate capability comparison.
- tests/fixtures/remaining: controlled graphs and planning expectations, including a 10,000-course chain.

No benchmark speedup is claimed. Hash behavior is average-case, not a guarantee. A genuine mid-file I/O failure and permission-denied access were not separately induced. Quoted CSV, arbitrary resource exhaustion, and semester scheduling are outside scope. Helper functions expect a structurally valid catalog; the loader and menu enforce those preconditions.
