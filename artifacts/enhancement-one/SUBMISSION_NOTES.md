# CS 499 Milestone Two submission notes

Joshua Kelly | November 15, 2026

## Contents and scope

The ZIP contains one original ProjectTwoDashboard.ipynb submission copy, one original CRUD_Python_Module.py, the complete enhanced application, synthetic demonstration data, dependencies and configuration example, all five automated test files, implementation documentation, test results, and a demonstration screenshot. The final enhancement narrative is a separate Word document.

The original artifact was developed in spring 2026. Its original CS 340 project report is dated April 19, 2026. The preserved local notebook and CRUD source matched the GitHub repository versions inspected during implementation. No application features were added or altered during final submission preparation.

## Transparent redactions

All 24 original coursework files remain unchanged locally, verified against the pre-enhancement SHA-256 baseline. The submitted notebook is intentionally not byte-identical to its preserved source.

The prior PRIVATE ZIP was reviewed, including three authored notebook copies (one inside the nested original ZIP) and a course-template notebook. Historical username/password assignments were found in the authored notebook copies. The new ZIP includes only one authored notebook copy. Its username and password literals were replaced with required environment lookups named CS340_MONGODB_USERNAME and CS340_MONGODB_PASSWORD. Existing code already imports os. Saved notebook outputs, execution counts, cell metadata, attachments, and nonessential notebook metadata were cleared to avoid carrying historical output or connection details. Minimal Python kernel metadata remains. Notebook JSON was reserialized. The dashboard logic, rescue filters, authorship text, and CRUD behavior were not changed.

The original CRUD module contains parameterized connection construction and is included byte for byte. REDACTIONS.json records original-source and submitted-copy hashes and the changes. A source hash describes the locally preserved file; a submission hash describes the redacted copy. The packaging scan checks every payload for non-generic credential values discovered in all local notebook copies and the nested original archive, verifies that notebook credential assignments contain no literals, and checks text files for credential-bearing MongoDB URIs. Generic identifier words such as username and password are permitted in code and documentation; they are not retained as assigned credentials. Secret values are not recorded in these notes or printed in verification output.

The redacted original notebook still requires its historical notebook dependencies, MongoDB setup, and missing logo to run. It is provided for artifact comparison. Use the enhanced application's README for the runnable demo.

## Deliberate exclusions

Duplicate notebook and CRUD copies, the nested original ZIP, macOS resource forks, historical screenshots, the large original project report, course templates, tutorial PDFs, course-reference images, and the Module One Word plan were omitted from this technical package. They remain preserved locally. CS 300 files, virtual environments, caches, real environment files, earlier draft deliverables, and the earlier unsafe packaging script are not included. The original long notebook path is retained so the existing regression test works without modification.

## Test evidence and outcome coverage

The implementation run recorded 62 passed, one live MongoDB integration test skipped, and four upstream warnings. No successful live database retrieval is claimed. Outcome 4 has strong implementation evidence; Outcomes 5 and 2 have documented evidence. Specific comparison-workflow reviewer feedback for Outcome 1 remains outstanding. The user's reported review of the submission materials is not presented as that missing workflow feedback.

## Integrity and submission

After extraction, run `python verify_checksums.py` from the package root. PACKAGE_SHA256.json covers every payload file, including these notes and the verifier. The manifest cannot hash itself. The adjacent submission SHA256SUMS.txt covers the final ZIP and Word document as whole files.

Only the final ZIP and final Word narrative need to be selected for submission. Nothing has been submitted or published automatically. Do not submit the superseded PRIVATE ZIP, which retains historical credentials.
