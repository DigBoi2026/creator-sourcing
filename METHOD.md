# Creator sourcing: final method (18 Dec 2026, set C added 23 Dec)

Two different kinds of people are being looked for. They overlap only a little, so each has its own rule.

## Scope as revised on 26 Dec 2026

- **Set A is the focus.** `data/set-a.csv` holds two tiers. Core: 15k followers or fewer, 2+ of the latest 12 reels over 40k, best reel 20x followers or more. Wildcard: up to 25k followers and one of: one very big reel (100k+ and 50x followers), one hit while posting twice a week or more, meets the proof at 15-25k followers, new and fast-growing with a reel over 40k, or two big reels at 10-20x. Wildcards are deliberate long shots: a single big reel did not predict another in testing.
- **Set B is a separate list.** `data/set-b.csv`: Core meets all four tests; Near misses exactly one and has a typical reel of 5k or more. Hashtags are no longer the main source for set B; it is fed from set C and set E.
- **Set C is lookalike discovery.** Partners' and proven picks' following lists are used to find more accounts like them. The introduction path is a bonus, not the point.
- **Set E is the Meta creator marketplace.** Searched by the owner in Meta Business Suite. The search API needs the `instagram_creator_marketplace_discovery` permission with advanced access, which the current token does not have.
- **Measuring can be free.** Instagram's official business discovery lookup, run through the brand's own account, returned followers, post count and likes, comments and views on the latest 12 posts for 14 of 16 test accounts. It cannot read personal accounts and gives no geotags, commenters or pinned flag. Roughly 200 lookups an hour.

## The two sets

| | Set A: arbitrage creators | Set B: community sharers |
|---|---|---|
| What is being bought | Proven skill at making content, at a low price | An audience that sees their posts week after week |
| Followers | 15,000 or fewer | Up to 80,000 |
| Proof | A1: 2 or more of the latest 12 reels over 40,000 plays, and a best reel at least 20 times their followers | Typical (median) reel of 10,000 plays or more, and at least half their follower count |
| Consistency | Not required | 2 or more reels a week, and a reel in the last 45 days |
| How to use them | Content for the brand's own channels and ads. Usage rights matter most here. | Gifting and ongoing relationship. Their own posts carry the reach. |
| How success is judged | How the content performs as an ad | Views and mentions on their own posts |

Common gates for both: Australian (confirmed by bio and geotags; "confirm location" accounts are checked by hand), the account's own reels only, pinned reels excluded, Instagram plays only.

A2 (one hit, and posting 2 or more times a week) is shown separately as unproven. One hit with slow posting goes on a watch list.

## Evidence

All tests label an account on its older reels and check what its newer reels did.

1. **One big reel does not predict another.** 20 of 68 accounts with a first spike spiked again (29%), against 22 of 82 comparable accounts (27%). p = 0.86. A lift of about 1.9 times or more is ruled out.
2. **A1 holds up.** Of accounts under 15,000 followers, 9 of 13 that met A1 on older reels posted 2 or more further reels over 40,000 in their next 12, against 5 of 37 others (69% against 14%, p = 0.0004). Their later typical reel was 7,900 against about 2,800.
3. **B holds up.** 8 of 8 accounts that met B on older reels kept a typical reel over 10,000 in their next 12, against 7 of 53 others (p < 0.0001). 6 of 8 were also still posting twice a week or more, against 3 of 53.
4. **A typical reel is stable.** Typical views in the older and newer halves of an account's reels correlate at 0.7. Spikes are not stable; ordinary performance is.
5. **A single hit is a weak sign of skill, not of interest.** Among 223 small Australian accounts, single-hit accounts posted less often than no-hit accounts (0.7 against 1.2 reels a week) but had about twice the typical reel (3,830 against 1,750).
6. **A2 is unproven.** 3 of 6 A2 accounts had another reel over 40,000, against 12 of 30 no-hit accounts. Too few to judge.
7. **Crossover is limited.** Of 266 Australian accounts, 31 met A only, 6 met B only and 7 met both.
8. **Shared commenters mark stronger accounts.** Accounts whose commenters also comment on other strong accounts were strong 34% of the time against 11% (about half of that gap is popularity). The commenters themselves are not creators: 0 of 7 screened.

## Limits of the evidence

- Samples are small: 13 A1 accounts and 8 B accounts in the main tests.
- The tests measure later reach, not business results. Nobody has been contacted, and no gifted or paid content has been measured. Set A's real test (ad performance) and set B's (views on a product post) have not been run.
- Accounts came from the top results of Australian trade hashtags, which favours businesses and already-popular content. About half of set A looks like businesses.
- Follower counts are today's, not the count when a reel was posted.
- The Australia check still lets some overseas travellers through; three of the eight B accounts in the test were not Australian residents.
- Thresholds (15,000 followers, 40,000 plays, 20 times, 10,000 typical, 2 a week) were chosen by judgement and should be revisited once outcome data exists.

## How accounts are found

1. Scrape the top reels for Australian hashtags (about 60 a tag).
2. Keep reels under 12 months old with 40,000 or more Instagram plays, and take their owners.
3. Look up each owner's profile: followers, bio, recent posts. Drop non-Australian accounts and those over 80,000 followers.
4. Scrape the latest 12 reels for the rest, best-connected first by commenter score.
5. Label each account A1, B, A1+B, A2, Watch or Neither.

What worked: reel-first hashtag sourcing (about 30c per strong account). What did not: brand tagged feeds, TikTok keyword search, Instagram account search, curator accounts, and treating commenters as candidates.

Costs: about US$0.0023 an item. A 12-hashtag run costs roughly US$6 in full mode.

## Set C: curated introductions (added 23 Dec 2026)

A third route, used as a source of candidates rather than a rule: the accounts that trusted partners follow.

- **Why following, not followers.** A partner's following list is short and is their own peer group. A follower list is long and mostly audience.
- **What was run.** Following lists for ten partners (capped at about 1,000 for the four who follow thousands): 6,522 follows, 6,105 distinct accounts, 337 followed by two or more partners.
- **What came out.** 190 Australian creators and trade accounts between 500 and 80,000 followers. Reach was checked for 102; 13 met set A or B (13%). 60% are in trades and 78 are earthmoving, civil or plant, where hashtags found almost none.
- **Overlap matters a little.** 3 of 35 accounts followed by one partner qualified, against 9 of 57 followed by two. Small sample.
- **Value.** Not a higher hit rate than hashtags (13% against about 17%). The value is that the accounts are on-niche and each comes with a partner who can make the introduction.
- **Partners form two circles.** Fitters (@ellittlefitter, @diggerblondie, @blonde_mechanics) and earthmoving (@earthworkshub, @embe_hire_healsjack_, @lawto_diggin, @thedirtcartel).
- **Limits.** A follow does not prove the two know each other; follow-backs were not checked. Sorting accounts into person, business or brand was automatic. Two accounts that passed the reach rule turned out not to be in Australia when the bios were read by hand.

Cost: about US$11.40 in total (US$4.57 for the lists, US$1.61 for profile lookups, US$5.22 for reel scrapes and tests).

## Reference partners

| Partner | Set | Notes |
|---|---|---|
| @ellittlefitter | A1+B | 7.4k followers, typical reel 11,300, about 3 reels a week |
| @diggerblondie | B | 50.9k followers, typical 47,500 to 57,400, 4 to 6 reels a week. Appears UK-based. Account is two months old. |
| @roamin_in_a_ram | Neither | 13.1k followers, typical 5,400. Value is frequent unprompted mentions, which reels do not show. A third kind of partner, found in the Tagged UGC history. |

## Not yet done

- A gifting or paid-content pilot to test real outcomes for each set.
- Hand review of the labelled accounts (creator or business, location, product fit).
- Counting who mentions the brand most in the Tagged UGC index, to find advocate partners.
- A live run of the current script. It has only been replayed on saved scrapes.
