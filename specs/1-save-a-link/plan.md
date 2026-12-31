# Plan: save a link

Claude's working notes. The [spec](spec.md) says what the product does; this says how, and is not updated after release.

**Rules check:** tests first, no paid services, notes stay in the browser, nothing private committed. No exceptions needed.

## Approach

Plain HTML, CSS and JavaScript in `site/`, with no build step and no packages.

| File | Job |
| --- | --- |
| `site/index.html` | The page, the form and the messages |
| `site/store.js` | Reads, checks and saves. Knows nothing about the page |
| `site/app.js` | Draws the page and handles the form |
| `site/style.css` | Looks, for light, dark, wide and phone screens |

## Saved data

One item in the browser's local storage, called `topic-shelf`:

```json
{"version": 1, "topics": [{"name": "Data AI", "entries": [{"url": "https://…", "note": "…", "savedAt": "2026-12-31T19:00:00.000Z"}]}]}
```

Entries are newest first. Later versions must still read version 1.

## Decisions

- **Read again just before each save,** so a second tab's entries are kept (C13).
- **If the saved data can't be read, never write over it.** Say so instead.
- **Show notes as text only,** never as page code (C14).
- **A security policy in the page** blocks it from sending data anywhere (C8).

## Risks

- Local storage holds about 5 MB: roughly 2,000 long notes. C12 covers it filling up.
