# Creator sourcing: the full process

A step-by-step account of how DiggerLid finds Australian Instagram creators, written so someone new can run it without the original session.
Written 29 December 2026.

Related files: `METHOD.md` (the rules and the evidence for them), `APPROACHES.md` (every route tried and what happened), `CAPTURED.md` (everyone found so far), `HANDOFF.md` (state of play and what to do next).

## Contents
1. What the process is for
2. Who and what is involved
3. The rules in full
4. Stage 1: build the candidate list
5. Stage 2: measure each account with the free lookup
6. Stage 3: label each account
7. Stage 4: hand check
8. Stage 5: the review page
9. Stage 6: decisions, tracker and outreach
10. The routine for one stretch
11. The paid hashtag pipeline
12. Set E: the Meta creator marketplace
13. Costs
14. When something goes wrong
15. Known weaknesses
16. Glossary

## 1. What the process is for

DiggerLid sells machinery covers, Pro Mats and grease in Australia. It wants two kinds of Instagram partner:

- **Set A, arbitrage creators.** Small accounts that have shown they can make reels that travel. They are cheap because their follower count is low. DiggerLid buys their content for its own channels and ads.
- **Set B, community sharers.** Accounts whose own audience reliably watches what they post. DiggerLid buys their reach through gifting and an ongoing relationship.

The process turns a long list of unknown accounts into a short, reviewed list in each set, at as close to zero cost as possible. It stops at a review page. Contacting people is a separate step that needs the owner's go-ahead.

## 2. Who and what is involved

| Thing | Role |
|---|---|
| The owner | Approves spending, reviews the shortlist, decides who is contacted |
| The @diggerlid Instagram business account | The identity the free lookup runs through |
| A Meta access token | Read from the environment variable `DL_AU_ACCESS_TOKEN`. Never written into a file |
| Apify | Paid scraping service. Key in `APIFY_API`. Used for hashtags and for pulling following lists |
| Trusted partners | Creators DiggerLid already works with or rates. Their following lists are the candidate source |
| SOCIAL SOURCER | A separate chat that owns the Creator Tracker and the daily scout. This process does not write to the tracker |

Partners whose following lists were pulled (ten in all, in two circles): fitters such as @ellittlefitter, @diggerblondie and @blonde_mechanics; earthmoving and trades such as @earthworkshub, @embe_hire_healsjack_, @lawto_diggin, @thedirtcartel, @hopkinsconstruction, @tradie.dad and @roamin_in_a_ram.

## 3. The rules in full

These are the exact tests in `scripts/analysis/label_free_lookup.py`. "Reels" means reels among the account's latest 12 posts.

**Gates (every account):**

| Gate | Test | If it fails |
|---|---|---|
| Readable | The lookup returns a profile | Labelled "unreadable" (personal accounts) |
| Size | Followers above 0 and no more than 80,000 | "over 80k or empty" |
| Location | The bio does not read as overseas | "foreign" |
| Enough reels | At least 4 reels in the latest 12 posts | "fewer than 4 reels" |

**Measures:**

| Measure | How it is worked out |
|---|---|
| Typical reel | The median view count across the reels |
| Big reels | How many reels have 40,000 views or more |
| Best reel | The highest view count |
| Hit | A reel with 40,000 views or more that is also at least 20 times the follower count |
| Reels a week | Reels posted in the last 30 days, divided by 30, times 7 |
| Fresh | The newest reel is no more than 45 days old |

**Set A core:** 15,000 followers or fewer, at least 2 big reels, and a best reel at least 20 times followers.

**Set B:** typical reel of 10,000 or more, typical reel at least half the follower count, at least 2 reels a week, and fresh.

**Set A wildcard** (only if not A core, and 25,000 followers or fewer). Any one of:

| Wildcard | Test |
|---|---|
| One very big reel | Best reel of 100,000 or more and at least 50 times followers |
| One hit, posts often | Exactly one hit, and at least 2 reels a week |
| Meets the proof at 15-25k | Between 15,000 and 25,000 followers, at least 2 big reels, best at least 20 times followers |
| New and fast-growing | 150 posts or fewer, at least 100 followers per post, and at least 1 big reel |

**Label given:** "A core + B" if both pass; otherwise "A core", "B", "A wildcard" or "none".

**Near B** exists only in `data/set-b.csv` from the earlier paid runs: an account that misses exactly one set B test and has a typical reel of 5,000 or more.

**Trade flag:** true if the bio, handle or name contains a trade word (operator, fitter, mechanic, carpenter, plumber, excavator, civil, diesel, farm, concrete, landscaping and similar). It is a hint for the reviewer, not a gate.

**Location grade** (`au_grade` in `scripts/discover.py`), from the bio and website only when using the free lookup:

| Grade | Meaning |
|---|---|
| likely | The bio mentions Australia, a state, a city or an Australian domain |
| unknown | Nothing either way |
| check | A non-Australian flag or travel wording appears. Read by hand |
| foreign | Overseas wording with no Australian wording. Dropped |

## 4. Stage 1: build the candidate list

This is the only step that cost money, and it has been done.

1. Choose the partners.
2. Pull the list of accounts each partner follows with an Apify actor (`scraping_solutions~instagram-scraper-followers-following-no-cookies`, about US$0.0007 a name, or `apify~instagram-followers-following-scraper`). Neither needs an Instagram login. Partners who follow thousands were capped at about 1,000.
3. Merge the lists and remove duplicates. Result: 6,105 distinct accounts across ten partners.
4. Remove accounts already measured in the paid run, DiggerLid's own team accounts, and @titansox.
5. Write the rest to `lookup/lookup_todo.json`: an `order` list of 4,649 handles and a `via` map saying which partner follows each.

The order is by partner: @earthworkshub, @hopkinsconstruction, @tradie.dad, @roamin_in_a_ram, then @thedirtcartel last because its list is mostly off-niche. Accounts followed by more than one partner sit with the first.

To add a new partner later: pull their following list (a paid step that needs the owner's approval of an amount), append the new handles to `order` and `via`, and run stage 2.

## 5. Stage 2: measure each account with the free lookup

Script: `scripts/free_lookup.py`. Run it from the repo root as `python3 scripts/free_lookup.py 6000`, where 6000 is the number of seconds to run.

What it does for each handle:

1. Finds the Instagram business account ID linked to the token (`me/accounts`).
2. Asks Meta's Graph API (version 21) for `business_discovery.username(HANDLE)` with these fields: username, name, biography, website, followers count, follows count, media count, and for the latest 12 posts: like count, comment count, timestamp, media type, product type (reel or not), view count and link.
3. Stores the answer in `lookup/graph_lookup.json` under the handle. If Meta refuses (usually a personal account), stores `{"unreadable": reason}`.
4. Reads the `X-App-Usage` header Meta sends with every reply. It reports the share of the app's allowance used.
5. If usage is 55% or more, saves and waits 10 minutes. Otherwise waits 1.5 seconds and continues.
6. Saves the file every 25 lookups and at the end.

Other behaviour:
- **Rate-limit errors:** waits 15 minutes and retries the same handle.
- **Network errors:** waits 30 seconds; stops after five in a row.
- **Quiet window:** pauses between 20:30 and 22:30 UTC (7:30 to 9:30 am Melbourne) so it does not compete with the daily tagged-content listener that uses the same token.
- **Resuming:** it skips any handle already in the file, so it can be stopped and restarted freely.

Pace: about 110 lookups per 100-minute stretch. The allowance belongs to the Meta app, so running several copies does not help and risks a block.

What the lookup cannot give: geotags, who commented, whether a reel is pinned, following lists, or anything from a personal account.

## 6. Stage 3: label each account

Script: `scripts/analysis/label_free_lookup.py`. Run from the repo root.

1. Reads `lookup/graph_lookup.json` and `lookup/lookup_todo.json`.
2. Applies the gates and tests in section 3.
3. Prints a count for each label and a line for every account that earned one.
4. Rewrites `data/set-c-free-lookup.csv`, sorted by label and then by typical reel. One row per account that reached the tests, including those labelled "none".

Because the file is rewritten each time, `git diff` on it after a run shows exactly which accounts are new.

## 7. Stage 4: hand check

The numbers let through accounts that should not be on the list. After each stretch, read the bio of every new labelled account and sort it:

- **Overseas:** add the handle and place to the `FOREIGN` list at the top of `scripts/review/build.py`. Common leaks: UK, US and New Zealand tradies with no country named in the bio.
- **Off-niche:** add to the `OFF` list with a two- or three-word reason (a cafe, a fashion label, a podcast). Use this only for accounts with no plausible link to trades, machinery, utes, touring or rural life.
- **Business, not a creator:** leave it in, and say so in the report. Some businesses are useful partners.
- **Paused:** a "reels a week" of 0.0 means no reel in the last 30 days. Leave it in and flag it.

Where a bio does not settle the location, say "not confirmed" and leave the decision to the reviewer. Thirteen of the current exclusions are marked "going by the bio (not confirmed)" for this reason.

## 8. Stage 5: the review page

Script: `scripts/review/build.py`, with `scripts/review/tpl.html` as the page template.

1. Reads `data/set-a.csv` and `data/set-b.csv` (earlier paid runs) and `data/set-c-free-lookup.csv` (free lookup).
2. Merges them by handle. An account in more than one set is shown once with all its sets.
3. Applies `FOREIGN` and `OFF`: those accounts move to an "Excluded" group with the reason shown, so the reviewer can overrule.
4. Adds a short "Outside rules" group: accounts that miss the rules but looked worth a human glance.
5. Strips email addresses and phone numbers from bios.
6. Writes `review/index.html`, a single self-contained page, and `data/captured-all.csv` and `CAPTURED.md`, the same list in sheet and document form.

The page shows, for each account: sets, followers, typical reel, reels over 40k, best reel, reels a week, location, source and bio, with Yes, Maybe and No buttons and a button to copy the decisions as text. Decisions are kept in the reviewer's browser only.

Before uploading, `scripts/review/shot.js` opens the page in a headless browser and reports any errors and how many accounts are shown.

The page is uploaded as a private artifact (https://claude.ai/artifact/7xHWUhJUEUtrfmyLGKAc5X). Only the owner can open it unless they share it.

## 9. Stage 6: decisions, tracker and outreach

Not started. The intended order:

1. The owner marks the review page and pastes the decisions back.
2. Approved accounts are added to the Creator Tracker. The tracker belongs to the SOCIAL SOURCER chat and is not shared with the Google account this work ran under, so either share it or hand the list to that chat.
3. A small pilot: gifting for set B, paid content for set A, to measure real outcomes. None of the rules has been tested against a real outcome yet.
4. Thresholds are revisited once outcome data exists.

Standing rule: nobody is contacted and nothing is added to the tracker without the owner's go-ahead.

## 10. The routine for one stretch

```
# 1. measure (about 100 minutes; safe to interrupt)
python3 scripts/free_lookup.py 6000

# 2. label
python3 scripts/analysis/label_free_lookup.py > /tmp/labels.txt

# 3. see what is new
git diff -U0 data/set-c-free-lookup.csv | grep '^+' | grep -Ev ',(none),'

# 4. hand check the new rows, update FOREIGN and OFF in scripts/review/build.py

# 5. rebuild the page and the captured list (run from scripts/review)
cd scripts/review && python3 build.py && node shot.js && cd ../..

# 6. commit
git add -A && git commit -m "Free lookup: Nth batch"
```

Then upload `review/index.html` over the existing review page, and report the new finds: set, followers, typical reel, best reel, and anything that needs a human look.

How many are left:
```
python3 -c "import json;t=json.load(open('lookup/lookup_todo.json'));d=json.load(open('lookup/graph_lookup.json'));print(len(d),'checked',len([h for h in t['order'] if h not in d]),'left')"
```

## 11. The paid hashtag pipeline

Script: `scripts/discover.py`. This was the first method and still works, but it costs money and finds mostly businesses.

1. Scrape the top reels for a set of Australian hashtags (about 60 items a tag).
2. Keep reels under 12 months old with 40,000 or more Instagram plays. Take their owners.
3. Look up each owner's profile. Drop overseas accounts and those over 80,000 followers.
4. Scrape the latest 12 reels for the rest, best-connected first by commenter score.
5. Label each account.

```
python3 scripts/discover.py --replay DIR                                 # free, on saved scrapes
python3 scripts/discover.py --live --tags a,b,c --budget 1 --reserve 4   # spends Apify credit
```

`--handles a,b,c` feeds handles in directly. `--full` scrapes every survivor. Use the reel scraper's play counts: the hashtag scraper's count includes Facebook plays, which the script subtracts. Check `GET /v2/users/me/limits` on Apify before any live run.

The paid route can see three things the free one cannot: geotags (a better location check), commenters (the node score), and pinned flags.

## 12. Set E: the Meta creator marketplace

Meta Business Suite has a creator search with filters for country, follower range, audience and interests. Searching it by program needs the `instagram_creator_marketplace_discovery` permission with advanced access, which the current token does not have. Until that is granted, the owner searches by hand.

Suggested filters, to match the rules: creator country Australia; followers 1,000 to 25,000 for set A and 5,000 to 80,000 for set B; audience mostly Australian; interests in trades, construction, machinery, farming, 4WD and touring. Paste the handles found into `lookup/lookup_todo.json` and run stages 2 to 5 on them.

## 13. Costs

| Item | Cost |
|---|---|
| Free lookup, labelling, review page | US$0 |
| Following lists for ten partners | US$4.57 |
| Paid set C run in total (lists, profiles, reels, tests) | About US$11.40 |
| Hashtag run, 12 tags, full mode | About US$6 |
| One Apify item | About US$0.0023 |
| Reel scrape for one account (12 reels) | About US$0.024 |

Apify plan: Starter, US$19 a month included. The monthly cap was raised in owner-approved steps to US$52 for the cycle ending 7 January 2027, and about US$51.65 of it is used. The daily tagged-content listener needs about US$0.15 to 0.25 a day from the same account.

Rule: no Apify spend and no cap change without an amount the owner has named.

## 14. When something goes wrong

| Symptom | Likely cause | What to do |
|---|---|---|
| A stretch looks up one or two accounts | It ran into the 20:30-22:30 UTC quiet window | Nothing. Start the next stretch |
| "rate limited, waiting 15 min" repeats | The app allowance is exhausted, perhaps by another job using the token | Let it wait. Do not raise the 55% ceiling without the owner's say |
| "stopping: repeated network errors" | Connection trouble | Restart; it resumes where it stopped |
| Token error on the first call | The token expired or lost a permission | The owner issues a new token and updates `DL_AU_ACCESS_TOKEN` |
| The machine restarted mid-stretch | Cloud sessions are temporary | Restart the script. At most 25 lookups are lost |
| Many accounts "unreadable" | Personal accounts | Expected: about 14% |
| An obviously overseas account is labelled | Bio names no country | Add it to `FOREIGN` |
| Progress figures on the page look wrong | They are typed into `tpl.html` by hand | Work them out from the files, then update the two strings |

## 15. Known weaknesses

- **No outcome data.** Every test so far measures later reach, not replies, sales or ad results.
- **Location is weak on the free route.** It rests on the bio. Expect to remove overseas accounts by hand at every refresh.
- **Pinned reels count.** An old pinned hit can make an account look stronger than it is.
- **Businesses pass easily.** Roughly half of set A looks like a business. Sorting person from business is done by reading bios.
- **Follower counts are today's**, not the count when a reel was posted.
- **Later lists drift off-niche.** @tradie.dad's list had many overseas tradies; @roamin_in_a_ram's is 4WD, touring and fishing rather than trades.
- **Thresholds were chosen by judgement** and should be revisited after a pilot.

## 16. Glossary

| Term | Meaning |
|---|---|
| Typical reel | The median views across an account's recent reels |
| Big reel | A reel with 40,000 views or more |
| Hit | A big reel that is also at least 20 times the follower count |
| Stretch or batch | One run of the lookup script, about 100 minutes and about 110 accounts |
| Partner | A creator DiggerLid already trusts, whose following list is used as a source |
| Free lookup | Instagram's official business discovery lookup through Meta's Graph API |
| Allowance | The share of Meta's rate limit the app has used, reported on every reply |
| Wildcard | A deliberate long shot in set A that misses the core test |
| Near B | Misses exactly one set B test |
| Set C | Not a list: the route of using partners' following lists as the source |
| Set E | The Meta creator marketplace as a source |
