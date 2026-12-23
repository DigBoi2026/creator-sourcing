# DeepSeek adversarial review

Model: deepseek-v4-pro. Tokens: 1,547 in, 15,167 out (12,548 of them reasoning).
Run on 16 Dec 2026 from an anonymised brief (no brand name, no Instagram handles, no script).
Everything below the line is DeepSeek's answer, verbatim.

---

**Overall: this is not yet a usable sourcing system; it is an unvalidated proxy with no outcome data. The live run produced 12 accounts and zero business results. The simulation is largely self-confirming and does not answer the central question.**

## 1. Flaws in the rule and its thresholds

- **50,000 followers is not "low fame."** The examples are 298–11.6k followers, so a 50k ceiling admits accounts that are 10–100x larger than the target. The absolute 40k-view floor also makes the rule internally inconsistent: for a 1k-follower account, 40k views is 40x followers; for a 50k account, the ratio requires 1M views. The rule is not comparing like with like.
- **Current followers are used as the denominator, but followers change after spikes.** A 6.9k-follower account with a 5.7M-view reel likely had far fewer followers at posting time. The rule therefore understates the true spike ratio for accounts that grew from prior virality, or overstates it for accounts that bought followers later.
- **"Not pinned" excludes self-selected proof.** Pinned reels are often the best evidence a creator believes a format works. Excluding them systematically removes signal.
- **The 12-month rule is not implemented.** The funnel scrapes only the latest 12 reels, which missed account A's 5.7M-view reel because it was older than the latest 12 posts. If the rule is "<=12 months," the data pipeline must fetch reels by date, not by count.
- **The 400-like threshold is weak.** It caught 15 of 19 reels >=40k views but generated 8 false alarms: PPV 65%, sensitivity 79%. Given the 5th-percentile likes/plays ratio of 0.3%, a 40k-view reel could have ~120 likes, so the threshold misses exactly the low-like-rate viral reels the brand may want.
- **The 5x-own-median test was dropped too easily.** The simulation says it only moved precision from 12.6% to 13.0%, but that depends on the simulation's median-view model. In real data, a median-based test is likely more robust than a fixed 40k floor because it adjusts for account size and posting volume.

## 2. Statistical errors

- **Selection bias and regression to the mean are the core problem.** The funnel selects accounts precisely because they had an extreme reel. Extreme values are followed by less extreme values, so "single hit" accounts will often look like they failed even if their true future performance is ordinary. Without a matched control group, you cannot estimate how much future views reflect skill versus mean reversion.
- **Base rates are assumed, not measured.** The simulation uses 5% "unlocked" prevalence. The live data has no labels. If true prevalence is 1–2%, the repeat precision of 28% in the simulation would fall substantially. The live 4/12 repeat share is only 33%, and those 4 are not validated as useful creators.
- **No control group exists.** You flagged accounts with spikes, but you did not track similar accounts without spikes over the same period. Without that, the rule could simply be selecting accounts that were lucky or trendy.
- **The thresholds were tuned on one tiny run.** Followers <=50k, >=40k views, >=20x followers, <=12 months, not pinned, active <=90 days, 400-like proxy, 5x-median dropped: this is many researcher degrees of freedom. The probability of overfitting is high.
- **Spike counts are truncated by the pipeline.** If an account posts more than 12 reels per year, "latest 12 reels" undercounts spikes. The repeat labels are biased downward.

## 3. Simulation assumptions: circular and unreliable

- **The simulation is circular.** It defines "unlocked" as having a higher probability of viral multipliers, then uses realized spikes to find unlocked accounts. The results mostly measure the model's own assumptions, not Instagram's real dynamics.
- **Key parameters are arbitrary and not varied structurally.** Pareto alpha 0.8, minimum 10x viral multiplier, p=12% vs 1%, lognormal sd 0.8, follower scaling exponent 0.3: all are chosen. The 27-setting sensitivity analysis only varies some parameters, not the model form.
- **It assumes independent reels.** Real Instagram virality is state-dependent: a viral reel can increase followers, which changes median reach; a trend can generate several spikes close together; algorithm boosting can persist briefly; creator fatigue can reduce future spikes. The model cannot capture this.
- **The outcome is not a business outcome.** "One of the next 3 reels >=40k views" is still a proxy. A creator could hit 39k, 39k, and 39k and be classified as not repeatable, while a creator with 40k, 2k, 2k would count as success. The brand's actual objective—gifting acceptance, organic reach, ad creative quality, cost per customer—is absent.
- **The results are too weak even under the model.** For 2–5 spikes, the base-case precision is only 28%, and the chance one of the next 3 reels reaches 40k is only 23%. That is not a strong signal to justify spending money.

**What would falsify the simulation:** a real longitudinal cohort showing that accounts with 2+ close-together spikes do not outperform matched controls on future reach; empirical estimates showing viral events are not repeatable within account; or real data showing the Pareto tail is thinner or the "unlocked" base rate is much lower.

## 4. Data and measurement problems

- **Facebook cross-post contamination is material.** The same reel was 203k plays via hashtag scraper and 79k via reel scraper. If the initial filter uses hashtag counts with an unclear subtraction method, it will include false positives.
- **51% of hashtag items were non-reels despite requesting reels.** That is 61 of 120 items. The waste is real, but quantitatively not the largest line item.
- **The biggest paid waste was the brand tagged feeds and TikTok search.** 80 brand-tag items plus 60 TikTok items = 140 items ≈ $0.36, about 32% of the $1.11 run, and produced 0 qualifying accounts and 1 already-known account. Non-reel items were only ~$0.16, or 14%.
- **No outcome data.** Nobody was contacted, no product was sent, no seeded reel was measured. The entire system is optimizing against unvalidated intermediate metrics.
- **Australian classification is weak.** Bio text plus geotags is not audience location. An account can be Australian-owned with overseas followers, or overseas-owned with Australian geotags.
- **Collab reels and ownership are noisy.** 20 of 145 reels belonged to other accounts. Misclassification can inflate or deflate spike counts.

## 5. Sourcing bias

- **Broad "Australian hashtag" top reels are not a sample of creators.** They are a sample of content that already went viral in those tags. In this run, the result was 7 of 12 accounts in earthmoving/plant, mostly small businesses. That is not a discovery engine for low-fame creators; it is a category/content bias.
- **The yield ledger rule drops a tag after 2 runs with 0 finds.** With 40 items per tag, variation is high. Two empty runs can happen by chance even for a useful tag. This is premature stopping.
- **There is no source of negative controls.** You cannot learn whether the rule works because you only follow accounts with spikes.

## 6. Cheapest experiments that would prove or kill the method

1. **Fix the reel-scraper input/actor.** Test alternate Apify actors/inputs to reduce the 51% non-reel rate. Cost: <$1. Value: roughly doubles usable hashtag items per dollar.
2. **Run a 90-day longitudinal validation with controls.** Take 30 repeat-spike accounts, 30 single-spike accounts, and 30 matched non-spike accounts from comparable follower/niche ranges. Scrape all reels posted in the next 90 days. Approximate cost: 90 profiles + 90 × 12 reels × 3 monthly checks ≈ 3,330 items ≈ $8.66. This directly tests whether repeat spikes predict future reach.
3. **Run a gifting/outreach pilot.** Contact 20 repeat and 20 single-spike accounts. Measure reply rate, acceptance, and subsequent seeded reel views. Product/shipping cost may be $200–500, but that is the first real outcome data. If repeat accounts do not clearly beat single-hit accounts, kill the method.
4. **Audit cross-platform measurement.** For 30 reels, pull both hashtag and reel scraper counts and compare. Cost: ~$0.16. This tells you whether the FB subtraction rule works.
5. **Estimate empirical simulation parameters from real data.** Scrape ~200 accounts × 12 reels = 2,400 items ≈ $6.24. Estimate the tail exponent, per-account overdispersion, and whether viral events repeat more than expected by chance.
6. **Test lower engagement thresholds.** From existing data, evaluate like thresholds of 100, 200, and 300 rather than 400. No scraping cost.
7. **Add a creator-like filter.** Bio contact, linktree, "DM for collab," media kit, previous branded content. This would reduce the small-business contamination before outreach.

## 7. Concrete changes ranked by expected value

1. **Run the longitudinal control study before scaling.** Highest EV because it tests the core repeat-spike hypothesis with real future data. Cost ≈ $8.66.
2. **Run the outreach/gifting pilot with single vs repeat arms.** Second-highest EV because it produces actual business outcomes. Cost: product/shipping.
3. **Fix the reel scraper to return reels only.** High, immediate operational EV. It reduces wasted items and increases candidate yield.
4. **Scrape reels by date, not latest 12.** Corrects the known miss of account A and makes the 12-month rule real. Cost is higher, but necessary.
5. **Tighten follower ceiling and replace fixed 40k with a tiered or median-based threshold.** Likely improves precision for true low-fame creators. Test before large rollout.
6. **Replace broad hashtag discovery with niche/creator-like sources and controls.** Reduces business bias.
7. **Reconsider the 5x-median filter instead of abandoning it.** Validate against future reels rather than trusting the simulation.

## Three conclusions the author is most likely wrong about

1. **"Repeat spikes close together are the signal."** This is not established. Close-together spikes can be one viral cluster, a trend, or algorithm momentum. The author's own simulation gives 2–5 spikes only 28% precision and only a 23% chance that one of the next three reels hits 40k. That is not a strong signal. Without future outcome data, "repeat" is an intermediate metric, not proof of an unlocked format.

2. **"Most budget waste is non-reel items from the hashtag scraper."** Quantitatively false. The 61 non-reel items cost about $0.16, or 14% of the $1.11 live run. The brand tagged feeds plus TikTok search cost about $0.36, over twice as much, and produced essentially nothing. The largest systematic waste is unvalidated single-hit accounts and the lack of outcome measurement, not non-reel scraper fees.

3. **"The cap of 5 spikes should go."** This is low-priority and possibly wrong. The author's own simulation says 6+ spikes has 85% precision, while 2–5 spikes has only 28%. The useful boundary is between 1 and 2+ spikes, and between 2–5 and 6+. Collapsing the cap throws away one of the few strong signals in the model. The cap is not the problem; the lack of real outcome validation is.
