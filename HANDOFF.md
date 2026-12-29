# Handoff note (29 December 2026)

Everything needed to pick this work up is in this repo. Read in this order: this note, `PROCESS.md`, `METHOD.md`, `CAPTURED.md`.

## Where things stand
- **Free lookup:** about 4,450 of 4,649 partner-followed accounts checked. About 200 remain, all near the end of the list. No Apify credit is being spent.
- **Captured so far:** 334 accounts, listed in `CAPTURED.md` and `data/captured-all.csv`. 121 set A core (12 of them also set B), 97 set A wildcard, 30 set B only, 16 near B, 10 outside the rules, 60 excluded with reasons.
- **Reviewed by the owner:** none yet. The review page is waiting.
- **Contacted:** nobody. **Added to the tracker:** nothing.
- **Tested against real outcomes:** nothing. No gifting or paid pilot has run.

## What is in the repo
| Path | What it is |
|---|---|
| `PROCESS.md` | The full process, step by step, with commands |
| `METHOD.md` | The rules and the evidence behind each |
| `APPROACHES.md` | Every approach tried and how data is collected and stored |
| `CAPTURED.md`, `data/captured-all.csv` | Everyone captured so far |
| `REVIEW.md` | The first hand-picked shortlist (23 Dec), now part of the review page |
| `CLAUDE.md` | Short notes for an AI session |
| `lookup/lookup_todo.json` | The 4,649 handles to check and which partner follows each |
| `lookup/graph_lookup.json` | Raw answers from the free lookup |
| `lookup/partner_following.json.gz` | The partners' following lists as pulled |
| `data/` | Labelled result sheets |
| `scripts/` | The lookup, labelling, review-page and hashtag scripts |
| `review/index.html` | The review page |
| `diagrams/index.html` | Four process diagrams |
| `docs/deepseek-review.md` | The outside adversarial review |

Not in the repo: the raw Apify scrapes from the hashtag and paid set C runs (about 260 MB). The labelled results from them are in `data/`.

## Pages
- Review page (private): https://claude.ai/artifact/7xHWUhJUEUtrfmyLGKAc5X
- Process diagrams (private): https://claude.ai/artifact/SH1hUaRrYMjxwu2aajKu4w

## To resume
1. Set `DL_AU_ACCESS_TOKEN` (Meta token for the @diggerlid business account) in the environment.
2. From the repo root run the routine in `PROCESS.md` section 10 until the "left" count is 0.
3. Rebuild and upload the review page.

## Decisions waiting on the owner
1. Review the page and mark Yes, Maybe or No.
2. Share the Creator Tracker, or hand the approved list to the SOCIAL SOURCER chat.
3. Approve a small gifting or paid-content pilot, the only way to test the rules against real outcomes.
4. Run set E searches in Meta Business Suite.
5. Whether to reset the Apify cap to US$19 after 7 January 2027.
6. Whether to move the SOCIAL SOURCER scout to the two-set rule.

## Security items
- Two old, disabled scheduled tasks ("DAILY ROUTINE V2" and "DiggerLid AU Daily Reports") hold a Meta access token and a Resend API key in plain text in their prompts. Rotate both keys and delete or edit those tasks.
- No keys are stored in this repo. Keep it private anyway: `data/` and `lookup/` hold public profile text that sometimes includes an email or phone number the account owner published.

## Standing rules
- Australia only. Ignore @titansox.
- Never contact a creator or add to the tracker without the owner's go-ahead.
- No Apify spend and no cap change beyond an amount the owner has named.
- No Instagram login routes and no reading Instagram pages directly.
