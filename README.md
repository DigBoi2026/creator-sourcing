# Creator sourcing

How DiggerLid finds Australian creators worth working with, the evidence behind the method, and the lists it has produced.
Started December 2026.

## Start here
- `HANDOFF.md`: where things stand and what to do next.
- `PROCESS.md`: the full process, step by step.
- `CAPTURED.md`: everyone captured so far.
- `METHOD.md`: the final method and the evidence for each rule.
- `APPROACHES.md`: every approach tried, and how the information is collected and stored.
- `REVIEW.md`: the current shortlist waiting for a human review.
- `CLAUDE.md`: notes for an AI session: where things are, keys by name, budget rules, standing rules.

## The three sets
- **Set A, arbitrage creators:** 15k followers or fewer, two or more recent reels over 40k plays, best reel at least 20 times their followers. Buy their content.
- **Set B, community sharers:** typical reel of 10k or more and at least half their followers, two or more reels a week. Buy their audience.
- **Set C, curated introductions:** accounts that trusted partners follow. A source of candidates, then labelled A or B.

## Layout
| Path | What it is |
|---|---|
| `scripts/discover.py` | The hashtag pipeline: source reels, filter, look up, scrape, label |
| `scripts/apx.py` | Small Apify helper used by the analysis scripts |
| `scripts/analysis/` | One-off analyses: validation tests, node graph, fingerprint, set C |
| `scripts/archive/` | Earlier versions of the pipeline (spiky rule, steady rule) |
| `data/` | Result sheets. Public Instagram data, including bio text. |
| `state/commenters.json` | Ledger of who comments on strong and ordinary accounts |
| `docs/deepseek-review.md` | Outside adversarial review of the first method |

## Running the pipeline
```
python3 scripts/discover.py --replay DIR                              # free, on saved scrapes
python3 scripts/discover.py --live --tags a,b,c --budget 1 --reserve 4   # spends Apify credit
```
It needs the `APIFY_API` environment variable. Never commit keys.

## Things to know
- The analysis scripts were written against a temporary working folder and read raw scrape files that are not in this repo. They document what was done; most will not run as they are.
- Raw scrapes (about 260 MB) are not committed.
- `data/` holds public profile text, which sometimes includes a contact email or phone number the account owner published. Keep this repo private.
- Nothing here has been tested against real outcomes yet. Nobody has been contacted.

## Rules
- Never contact a creator or add to the tracker without the owner's go-ahead.
- Do not spend Apify credit beyond an amount the owner has named, and do not raise the cap unasked.
