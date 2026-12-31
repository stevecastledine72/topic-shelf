# Topic Shelf

Read before any work:

- Rules: `.specify/memory/constitution.md`. They come first if anything here disagrees.
- Product: `docs/product.md`

Routes, as commands:

- `/checkin`: what is open and the next step. Run it before starting work.
- `/feature <ticket>`: from ticket to live.
- `/bug <ticket>`: from report to fixed.

Facts:

- The product is the `site` folder: plain HTML, CSS and JavaScript, no build step. Merging a change to it releases it.
- The spec folder is `specs/<ticket>-<name>`. Never let Spec Kit pick the number.
- Tests: `pytest tests/factory`, and `pytest tests/site` with the site served at http://localhost:8080, or BASE_URL set to another address.
- Keep explanations short and in plain English. End each step with one next action.
