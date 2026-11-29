# Implementation facts and original comparison

## Source and scope

Author: Joshua Kelly. Original: CS 340 Project Two Animal Rescue Dashboard. The original project report is dated April 19, 2026. The preserved local notebook and CRUD module matched the GitHub repository blobs inspected on November 15, 2026. The submission notebook is a transparently redacted copy; see `REDACTIONS.json` at the package root for original and submitted hashes. Local coursework is unchanged.

Scope references: Module One plan (retained locally as `documentation/Module_One/Joshua Kelly - Module One.docx`) and the official CS 499 Milestone Two Guidelines and Rubric supplied from the SNHU Module Three folder. The separate saved Module One submission in the SNHU course folder has the same Category One plan. No instructor feedback was found in the inspected workspace and course folders. Instructor approval or requested changes are therefore not claimed.

## Original and enhanced behavior

| Area | Original | Enhanced |
| --- | --- | --- |
| Execution | JupyterDash notebook with setup, layout, and callbacks together | Standalone Dash application factory and focused Python modules |
| Database | Generic CRUD class; broad exceptions print driver errors; errors can resemble empty results | Read-only repository; reused MongoClient; bounded timeouts; safe error messages; explicit empty-result status |
| Configuration | Notebook connection settings | Validated environment variables; no embedded credential values |
| Identity | MongoDB `_id` discarded; map uses row positions | Typed stable `_id` strings; selected row IDs survive sorting |
| Comparison | User remembers details while switching rows | Session shortlist, side-by-side fields, duplicate prevention, remove and clear |
| Missing data | Assumes map columns and coordinates are usable | Unknown comparison attributes; explicit missing-location and empty-state messages |
| Filtering | Three rescue presets, All and Reset, native table filtering | Same rescue queries, proven by direct original-function regression tests |
| Chart and map | Pie chart and selected-row map | Filtered breed counts and ID-based map selection; invalid coordinates rejected |
| Testing | No automated tests supplied | Domain, repository, callback, browser, and optional live integration tests |

## Design decisions and trade-offs

The application retains Python, Dash, Plotly, dash-leaflet, and PyMongo. JupyterDash and pandas are unnecessary for the new application. The existing dashboard purpose and rescue criteria remain intact. Explicit modules allow comparison rules and data failures to be tested without a notebook or a running database.

The session store contains IDs only. Comparison attributes are read from trusted repository results, not browser-supplied animal fields. Typed database IDs distinguish an integer key from a string key. The application does not assume that two shelter records with the same animal_id or breed are the same database document.

The complete configured collection is the permitted record scope for local use. Category filters are selection aids, not authorization rules. Shortlisted records remain comparable after changing categories. A 20-animal limit bounds session state and comparison size. Invalid and deleted records are removed on a successful refresh. A database outage preserves valid-looking IDs for recovery but hides comparison attributes. Clear still works without database access, and removal can reduce stored IDs during an outage.

The repository performs full reads, including a fresh collection read for shortlist validation. This favors straightforward correctness and separation of responsibilities for this milestone. It has no measured performance benefit, and performance claims are intentionally excluded. All database optimization work remains deferred.

## Course outcome evidence

| Outcome | Planned alignment and actual status |
| --- | --- |
| 1 Collaborative environments | Planned, pending. A reviewer task is provided below, but no reviewer response or resulting design decision has been collected. |
| 2 Professional communication | Progress supported by user setup instructions, architecture documentation, test reporting, and the comparison labels. The narrative was finalized at Joshua's request after his reported review. Oral communication is not claimed here. |
| 3 Algorithmic design and trade-offs | Not a primary Category One outcome in the Module One plan. The comparison implementation does not replace the separate CS 300 milestone. |
| 4 Computing solutions that deliver value | Supported by the modular working dashboard and the tested animal comparison workflow. |
| 5 Security mindset | Supported by environment configuration, safe errors, read-only access methods, permitted-field normalization, ID validation, and server-side resolution. Database account privileges and deployed authentication were not verified or implemented. |

The planned outcome coverage remains 1, 2, 4, and 5. Outcome 1 requires additional evidence. Live database validation remains pending rather than being represented as completed plan coverage.

## Reviewer task for Outcome 1

Ask a reviewer to select two rescue candidates, add both to the shortlist, compare breed, age and sex, change a rescue filter, remove one candidate, and clear the list. Record their role, date, observed difficulty, and specific suggestion. Then document the decision to accept or reject that suggestion and why. This is a proposed review task, not evidence that a review occurred.

## Rubric readiness

The artifact performs the planned modularization and adds the comparison feature. The package contains original and enhanced technical files. A separate final Word narrative addresses origin, inclusion rationale, skills, improvements, outcome coverage, and implementation challenges. The reflection uses Joshua's supplied observations. Specific reviewer feedback about the implemented comparison workflow remains outstanding for Outcome 1. No automatic publication or submission has occurred.

Technical references: [Dash row IDs and native table interaction](https://dash.plotly.com/datatable/interactivity) and [MongoClient connection management](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/mongoclient/).
