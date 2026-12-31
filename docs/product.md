# Topic Shelf: product spec

**Status:** Approved by Steve, 31 December 2026
**Written:** 31 December 2026

## In one line

Save what you learn about a topic, then turn it into a skill that lets Claude answer from sources you chose.

## The problem

People who need to get up to speed on a subject save links by email, chat or bookmark, then rarely go back to them. What they learned from each one is lost. When they ask Claude about the subject, it doesn't know which sources they trust.

## Who it is for

- **First user:** Steve, learning about data and AI topics.
- **Then:** anyone who has to learn a subject quickly, such as consultants and new starters.

## What it must do

1. Save a link under a topic, with a short note on what you learned.
2. Show everything saved on a topic.
3. Correct or delete anything saved.
4. Download a topic as a Claude skill that names the source of each point.
5. Save a backup file and load it again.
6. Offer a "Report a problem or suggest something" link.

## What it won't do

- Read web pages, posts or videos for you. Your note is what counts.
- Use AI itself. That keeps it free to run and needs no keys.
- Have accounts, sharing, or syncing between devices.
- Send your notes anywhere. They stay in your own browser.

## What users must be told

- Clearing the browser's data deletes the shelf, so backups matter.
- A skill is only as good as the notes in it. It does not make Claude an expert by itself.

## How success is measured

Checked four weeks after the first release. Then we carry on, change it or stop.

| Question | Target |
| --- | --- |
| Does Steve use it? | At least 10 links with notes on one topic |
| Does the skill help? | Ask Claude the same 10 questions with and without it. The skill gives the better answer to at least 7, and names the right source |
| Can someone else use it? | One other person saves a link and downloads a skill in 5 minutes, without help |

## Feature list, in order

| Order | Feature | Why now |
| --- | --- | --- |
| 1 | Save a link and note under a topic, and see the list | Nothing works without it. This is the trial feature |
| 2 | Download a topic as a Claude skill | The main reason to use it |
| 3 | Backup and restore | Protects people's notes |
| 4 | Correct and delete | Needed before others use it |
| 5 | Report link | Needed before others use it |

**A cheap test before feature 2:** make one skill by hand from a few of Steve's notes and try the 10 questions. If it doesn't help, stop or rethink before building more.

## Biggest risks

- **The skill may not beat Claude on its own.** The cheap test checks this early.
- **Similar tools exist.** They turn a document or website into a skill in one go. Topic Shelf builds up from your own notes over time. If that difference doesn't matter to users, we stop.

## Approval

Approved by Steve in chat on 31 December 2026.
