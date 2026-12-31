# Save a link and note under a topic, and see the list

**Status:** Approved by Steve, 31 December 2026
**Ticket:** #1
**Last changed:** 31 December 2026

## Why

People who are learning a subject send themselves links, then forget both the link and what they learned from it. This gives each link a home and a note, so the learning is kept.

## What the user can do

1. Open the page and see their topics, or a short welcome if there is nothing saved yet.
2. Enter a link, a topic and a note on what they learned, then save. They can pick a topic they already use or type a new one.
3. Choose a topic and see everything saved in it, newest first. Each entry shows the note, the link and the date saved.
4. Click a link to open it in a new tab.
5. Come back later in the same browser and find it all still there.

## Rules

- **R1:** A link, a topic and a note are all needed. The note is the point, so it can't be left out.
- **R2:** A link must be a web address starting with http:// or https://.
- **R3:** "Data AI" and " data ai " are the same topic. The first spelling used is the one shown.
- **R4:** A link can be saved once in each topic. It can also be in other topics.
- **R5:** Notes stay in this browser. The page sends them nowhere, and says so. It also says that clearing the browser's data deletes them.
- **R6:** Everything works on a phone and with a keyboard alone.

## Checks

- **C1:** Given an empty shelf, when I open the page, then I see a welcome that says what to do first.
- **C2:** Given an empty shelf, when I save a link, a new topic and a note, then the topic opens and shows my entry with today's date.
- **C3:** Given a topic with one entry, when I save another to it, then both show, with the new one first.
- **C4:** Given two topics, when I switch between them, then I see only the entries for the one I chose, and how many each has.
- **C5:** Given saved entries, when I close the page and open it again, then they are all still there.
- **C6:** Given the topic "Data AI", when I save to " data ai ", then the entry joins "Data AI" and no second topic appears.
- **C7:** When I open the page, then I see where my notes are kept and what would delete them.
- **C8:** When I use the page, then nothing I typed is sent over the internet.
- **C9:** Given a phone-sized screen, then nothing is cut off, and I can save an entry using only the keyboard.

## What could go wrong

- **C10:** If something is missing, the note is too long, or the link isn't a web address, the page says what to fix beside that box and keeps everything I typed.
- **C11:** If the link is already in that topic, the page says so, shows the entry I have, and doesn't save it twice.
- **C12:** If the browser refuses to save, for example because its storage is full or blocked, the page says it was not saved and keeps what I typed.
- **C13:** If the page is open in two tabs, saving in one doesn't lose what was saved in the other.
- **C14:** If a note contains code or symbols, it shows exactly as typed and is never run.

## Not included

- Correcting or deleting an entry: ticket #4. Until then, a mistake stays on the shelf.
- Downloading a skill: ticket #2.
- Backup: ticket #3.
- A report link: ticket #5.
- Search, or fetching a page's title from its link.

## Assumed

- Notes can be up to 2,000 characters, with a count shown near the limit.
- Two links count as the same only if the address matches, ignoring spaces around it.

## Approval

Approved by Steve in chat on 31 December 2026.
