# Approaches tried and how the information is collected

A record of every route tried for finding Australian creators, what each one cost and returned, and how the data moves from Instagram to the review page.
Written 29 December 2026. `METHOD.md` holds the rules and the evidence for them; this file is the history and the plumbing.

## 1. The approaches, in the order they were tried

| # | Approach | How it collects | Cost | Result | Status |
|---|---|---|---|---|---|
| 1 | Hashtag reels, "spiky" rule | Apify scrapes the top reels for Australian trade hashtags, keeps reels over 40k plays, then looks up each owner | About US$0.0023 an item; about US$6 for 12 hashtags | Finds strong accounts at about 30c each, but about half are businesses and the pool is already-popular content | Works; no longer the main source |
| 2 | Single-spike rule | Label an account on one big reel | No extra cost (same scrapes) | One big reel did not predict another: 29% against 27% for comparable accounts | Dropped as a rule; kept only as a wildcard |
| 3 | Steady rule, then the two-set rule | Scrape the latest 12 reels for each candidate and measure the typical reel and posting rate | About US$0.024 an account | Set A core and set B both held up when tested on later reels | Current rule |
| 4 | Brand tagged feeds, TikTok keyword search, Instagram account search | Apify | Small | Too few usable accounts | Dropped |
| 5 | Commenter nodes and curator accounts | Record who comments on strong accounts; score candidates by shared commenters | No extra cost (same scrapes) | Useful for ranking candidates (34% strong against 11%). The commenters themselves are not creators | Ranking only |
| 6 | Lookalikes of proven partners, and a mechanics search | Hashtag and profile scrapes aimed at accounts like @diggerblondie and @ellittlefitter, and at Australian diesel and mobile mechanics | Apify, within the monthly caps approved at the time | Sheets in `data/diggerblondie-lookalikes.csv` and `data/mechanics-australia.csv` | Done once; superseded by set C |
| 7 | Set C, paid | Apify pulls the lists of accounts that ten trusted partners follow, then looks up profiles and reels | About US$11.40 in total | 6,105 accounts, 190 Australian creators and trade accounts, 13 of 102 checked met set A or B. On-niche, where hashtags were not | Replaced by the free lookup |
| 8 | Set C, free lookup | Instagram's official lookup, through the brand's own account, on every account the partners follow | US$0 | About 4,195 of 4,649 checked so far; 93 set A core, 84 wildcards, 47 set B before hand checks | Running; the current main source |
| 9 | Set E, Meta creator marketplace | Searches inside Meta Business Suite | US$0 | Not run. The brand's access token lacks the permission the search needs, so the owner has to search by hand | Waiting on the owner |
| 10 | Agents searching the web for names | Web search by sub-agents | Agent usage only | Judged unlikely to help: it finds names, not the reel numbers the rules need | Not pursued |
| 11 | Reading Instagram pages directly, or with a login | n/a | n/a | Blocked, and not allowed | Never use |

Outside checks on the method: an adversarial review by a second model (`docs/deepseek-review.md`) and simulated runs (`scripts/analysis/sim.py`).

## 2. What each source can and cannot see

| | Apify scrapers | Official Instagram lookup |
|---|---|---|
| Cost | Paid per item, against a monthly cap | Free |
| Accounts readable | Any public account | Business and creator accounts only; personal accounts return nothing |
| Followers, bio, post count | Yes | Yes |
| Latest posts with likes, comments, views | Yes | Yes, latest 12 |
| Geotags | Yes | No |
| Who commented | Yes | No |
| Pinned flag | Yes | No |
| Following lists | Yes | No |
| Speed | Fast | About 110 accounts per two-hour stretch |

Consequences of using the free lookup:
- The list of accounts to check still came from one paid step: the partners' following lists (approach 7).
- Location rests on the bio alone, so more overseas accounts slip through and are removed by hand.
- Pinned reels cannot be excluded, so an old pinned hit can count toward "best reel".
- About 14% of accounts are unreadable (personal accounts). The owner has accepted this.

## 3. How the free lookup collects, step by step

1. **The list.** `setc/lookup_todo.json` (working folder, not in this repo) holds 4,649 handles and which partner follows each. Order: @earthworkshub, @hopkinsconstruction, @tradie.dad, @roamin_in_a_ram, then @thedirtcartel last because its list is mostly off-niche.
2. **The lookup.** `scripts/free_lookup.py` asks Meta's Graph API, through the @diggerlid business account, for each handle's name, bio, website, followers, following count, post count, and the latest 12 posts with likes, comments, views, date, type and link. The access token is read from the `DL_AU_ACCESS_TOKEN` environment variable and is never written to a file.
3. **Pacing.** Meta reports how much of the app's allowance is used on every reply. The script stops at 55% and waits, which works out at about 110 lookups per two-hour stretch. It also pauses between 20:30 and 22:30 UTC. Sub-agents cannot speed this up, because the allowance belongs to the app, not the session.
4. **Storage.** Raw answers go to `setc/graph_lookup.json` in the working folder, saved every 25 lookups.
5. **Labelling.** `scripts/analysis/label_free_lookup.py` reads the raw answers and writes `data/set-c-free-lookup.csv`, one row per account that has enough reels to judge.
6. **Commit.** Each stretch is committed as "Free lookup: Nth batch".

Columns in `data/set-c-free-lookup.csv`:

| Column | Meaning |
|---|---|
| handle | Instagram handle |
| label | A core, A wildcard, B, A core + B, none, unreadable, fewer than 4 reels, over 80k or empty, foreign |
| why | For wildcards, which wildcard test it met |
| followers, posts | From the profile |
| typical_reel | Median views across the reels in the latest 12 posts |
| reels_over_40k | For example 3/11: three of eleven reels passed 40k views |
| best | Views on the best reel |
| posts_per_week | Reels a week across the latest 12 posts |
| trade | Whether the bio reads as a trade or machinery account |
| followed_by | The partner whose following list it came from |
| australia | likely, unknown or check, from the bio text only |
| bio | Bio text as published |

## 4. From labelled rows to the review page

1. `data/set-a.csv` and `data/set-b.csv` hold the picks from the earlier paid runs. `data/set-c-free-lookup.csv` holds the free-lookup picks.
2. `scripts/review/build.py` merges the three, then applies two hand-kept lists inside the script: `FOREIGN` (accounts whose bios show they are overseas) and `OFF` (accounts that pass the numbers but are plainly off-niche, such as a cafe or a fashion label). Both lists grow each time the page is refreshed, after the new rows are read by hand.
3. It writes `review/index.html`, which is uploaded as a private review page. Each account shows its set, numbers, source and a Yes / Maybe / No choice.
4. `shot.js` (working folder) opens the page in a browser and confirms it loads without errors before each upload.

The page was last refreshed through batch 29. Batches 30 onward are in the CSV but not yet on the page.

## 5. Where everything lives

| What | Where | Durable? |
|---|---|---|
| Method, rules, evidence | `METHOD.md` | In this repo |
| This record | `APPROACHES.md` | In this repo |
| Labelled results | `data/*.csv` | In this repo |
| Scripts | `scripts/` | In this repo |
| Review page source | `review/index.html` | In this repo, and uploaded as a private page |
| Raw free-lookup answers and the to-do list | Session working folder | No: lost if the session's machine is cleared |
| Raw Apify scrapes (about 260 MB) | Session working folder | No |
| Older copies of the method and sheets | Google Drive folder "Creator discovery - steady rule (Dec 2026)" | Yes, but out of date |
| The repo itself | This session's machine only | No: it has not been pushed to GitHub |
| Creator Tracker | Belongs to the SOCIAL SOURCER chat | Not readable from this Google account |

## 6. What is not collected

- No outcome data. Nobody has been contacted, so there are no replies, rates, gifted posts or ad results.
- No audience location. "Australian" means the creator, judged from the bio, not their viewers.
- No follower history. Follower counts are today's, not the count when a reel was posted.
- Nothing from personal accounts.
- Nothing from the Meta creator marketplace yet.

## 7. Rules that apply to every approach

- Australia only. Ignore @titansox.
- Never contact a creator or add to the tracker without the owner's go-ahead.
- No Apify spend and no cap change beyond an amount the owner has named. The cap stands at US$52 for the cycle ending 7 January 2027.
- No Instagram login routes and no reading Instagram pages directly.
- Keys are named, never written down.
