# Joshua Kelly Computer Science ePortfolio

Existing GitHub Pages site: https://joshuamkelly.github.io/

Start with [the home page](index.html) and [Enhancement One](enhancement-one.html). The portfolio presents source and documentation; it does not host a running Python/Dash/MongoDB service.

## Structure

- `index.html`: portfolio overview and existing capstone sections.
- `enhancement-one.html`: original purpose, changes, demonstration, outcomes, and resources.
- `narrative.html`: unchanged completed narrative text.
- `source.html`: readable original and enhanced Python source.
- `technical.html`: setup, architecture, limitations, and current verification.
- `publication-notes.html`: provenance and historical-record context.
- `assets/site.css`: shared responsive stylesheet.
- `artifacts/enhancement-one/`: audited original publication copies, complete enhanced application, tests, synthetic data, and historical technical records.
- `downloads/`: source ZIP, unchanged Word narrative, and SHA-256 checksums.
- `.nojekyll`: serve the prepared static files directly.

## Local preview

Run `python3 -m http.server 8765 --bind 127.0.0.1` from this directory and open http://127.0.0.1:8765/.

For the application, follow [its README](artifacts/enhancement-one/enhancements/01_Software_Engineering/README.md). It runs separately from this website.

## Publication

Retain the existing GitHub Pages deployment from `main`. Review only this site directory for publication, never the parent CS 499 workspace. Original private coursework and other enhancements are outside this directory. See the publication notes for credential redactions and runtime limits.
