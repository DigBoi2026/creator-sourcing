# Creator sourcing: notes for an AI session

## Files (this repo)
- `METHOD.md`: the final method and its evidence. Read this first. `APPROACHES.md`: history of approaches and the data flow. `REVIEW.md`: the shortlist awaiting review.
- `scripts/discover.py`: the pipeline (two-set rule). `scripts/archive/`: earlier rules. `scripts/analysis/`: one-off tests.
- `data/`: labelled accounts (`two-sets.csv`, `set-c-shortlist.csv`, `partner-eval.csv` and others). `state/commenters.json`: commenter ledger.
- `docs/deepseek-review.md`: the outside adversarial review, verbatim.
- A copy of everything is also in the Drive folder "Creator discovery - steady rule (Dec 2026)":
  https://drive.google.com/drive/folders/12Gzr1l4bXAcKiFTtRpMfKe2mBUbz3nvW
- Tagged UGC folder: https://drive.google.com/drive/folders/11SVgjVmGmTpI34j-WHoFnWjHUtSkoyjY
- Tagged UGC index (sheet): https://docs.google.com/spreadsheets/d/1cjm38wDUgEV4UAOfIwHAYcBhoQE92vrxI6HfcvrXt3w
- The Creator Tracker and the daily/weekly scout routines belong to the SOCIAL SOURCER chat. The tracker is not shared with the personal Google account, so sessions on that account cannot read or write it.

## Keys and environments (names only, never values)
- Apify: env var `APIFY_API`, present in cloud environments "DiggerLid — Work" and "Matthew - Personal".
- DeepSeek: saved network secret for api.deepseek.com on "Matthew - Personal" only. Use model `deepseek-v4-pro` with max_tokens 24000 or more (8000 returns empty).
- A session cannot switch between these environments; start a helper session in the one that has the key.

## The rule (final, 18 Dec 2026: full write-up and evidence in METHOD.md)
- Two sets with little overlap. Followers <= 80k, Australian, own reels only, pinned excluded.
- Set A1, arbitrage creators: <= 15k followers, 2+ of the latest 12 reels over 40k plays, best reel >= 20x followers. Buy their content; usage rights matter.
- Set B, community sharers: typical reel >= 10k and >= half their followers, 2+ reels a week, active in the last 45 days. Buy their audience.
- A2 (one hit, posting 2+ a week) is unproven. One hit alone is a watch-list item: a single spike does not predict another (29% vs 27% for controls).
- Evidence: A1 9 of 13 vs 5 of 37 posted 2+ more big reels (p = 0.0004). B 8 of 8 vs 7 of 53 kept a typical reel over 10k.
- Reference partners: @ellittlefitter (A1+B), @diggerblondie (B, appears UK-based), @roamin_in_a_ram (neither: an advocate, found via the Tagged UGC index, not reels).
- Not yet tested: any real outcome (replies, gifted-product reels, ad performance). That needs a pilot and the owner's go-ahead.

## Set C: curated introductions
- Source: the following lists of trusted partners, via `scraping_solutions~instagram-scraper-followers-following-no-cookies` (about US$0.0007 a name) or `apify~instagram-followers-following-scraper`. Both work without a login.
- Run 21-23 Dec 2026 on ten partners: 6,105 accounts followed, 190 Australian creators and trade accounts, 102 reach-checked, 13 in set A or B (13%). On-niche and each comes with an intro path.
- Four partners follow thousands of accounts and were capped at about 1,000.

## Commenter nodes
- `state/commenters.json` records which commenters appear on steady and not-steady accounts. `discover.py` updates it on every live run.
- `node_score` = how many of an account's commenters also comment on other, mostly steady accounts. Tested leave-one-out on 294 accounts: 34% steady with a score of 1+, 11% with 0. About half of that gap is popularity (popular accounts get more comments).
- Use it to rank candidates. Do not treat the commenters themselves as creators: 24 were screened and none was steady.
- Brand tags and mentions carry no signal. Follower lists are not available for Instagram without a login.
- `nodes.py` reruns the node analysis on saved scrapes.

## Running it
- Free replay: `python3 scripts/discover.py --replay DIR`. Live: `python3 scripts/discover.py --live --tags a,b,c --budget 1 --reserve 4`.
- Feed handles directly with `--handles a,b,c`; `--full` scrapes every survivor instead of the like-count shortcut.
- Costs: about US$0.0023 per item. Hashtag scrape 60 items a tag; reel scrape about US$0.024 an account for 12 reels.
- Use reel-scraper play counts. The hashtag scraper's count includes Facebook plays; the script subtracts them.

## Apify budget
- Plan: Starter, US$19 included a month; cycle resets on the 8th. The usage cap stands at US$52 (raised in owner-approved steps during Dec 2026).
- The daily tagged-UGC listener needs roughly US$0.15-0.25 a day. Check `GET /v2/users/me/limits` before any live run.
- Do not raise the cap or spend beyond an amount the owner has named.

## Standing rules
- Never contact a creator or add to the tracker without the owner's OK.
- Ignore @titansox.
- Known weak spots: the Australia check still needs a manual look for "confirm location" accounts; half of hashtag items come back as photos, not reels; most finds are small businesses, so filter for creators by hand.
