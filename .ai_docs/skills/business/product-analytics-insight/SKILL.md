---
name: product-analytics-insight
description: >
  Analyze product analytics data to find actionable growth, retention,
  activation, engagement, conversion, and monetization insights. Use when the
  user asks about Amplitude, Mixpanel, Google Analytics, GA4, funnels, cohorts,
  retention, event tracking, product metrics, dashboard interpretation, or
  product growth experiments based on usage data.
---

# Product Analytics Insight

Use this skill to turn product usage data into clear product decisions,
diagnoses, and experiments.

## Quick start

Start by framing the analytics brief:

- **Product**: what product, feature, app, site, or workflow is being analyzed.
- **Goal**: growth, activation, retention, engagement, conversion, revenue,
  expansion, churn reduction, or feature adoption.
- **Analytics source**: Amplitude, Mixpanel, GA4, BigQuery, warehouse export,
  CSV, dashboard screenshots, or manually provided metrics.
- **User segment**: new users, activated users, paid users, trial users,
  enterprise accounts, creators, developers, marketplace sides, etc.
- **Time window**: date range, release window, campaign period, cohort window,
  or before/after comparison.
- **Decision**: what the user needs to decide after the analysis.

If details are missing, make reasonable assumptions, state them briefly, and
continue. Ask questions only when the missing detail changes the analysis
materially, such as not knowing the core conversion event or time window.

## Evidence rules

- Prefer raw exports, event tables, dashboard values, query results, or
  screenshots from analytics tools over memory or anecdote.
- Treat tracking implementation as a possible source of error. Check event
  definitions, identity stitching, deduplication, bot/internal traffic, timezone,
  attribution windows, and sampling before drawing strong conclusions.
- Separate observed facts from inference. Say "inference" when explaining why a
  metric changed or what may be causing a drop-off.
- Avoid vanity metrics as primary evidence. Tie analysis to user value,
  business outcomes, or a product decision.
- For external benchmarks, use current sources and label them as context, not
  proof that the product is healthy or unhealthy.

## Core metrics

Choose metrics that fit the product model:

- **Acquisition**: sessions, signups, source quality, CAC proxy, landing
  conversion, campaign cohorts.
- **Activation**: first value moment, onboarding completion, setup success,
  time-to-value, first key action.
- **Engagement**: active users, frequency, depth, feature adoption, core action
  rate, healthy usage.
- **Retention**: cohort retention, rolling retention, return frequency,
  resurrection, churn, account survival.
- **Conversion**: funnel completion, checkout, trial-to-paid, free-to-paid,
  sales-assist handoff.
- **Monetization**: ARPU, expansion, contraction, LTV proxy, paywall views,
  upgrade intent, plan mix.
- **Quality**: errors, latency, failed jobs, support contact rate, refund rate,
  rage clicks, dead ends.

Define the numerator, denominator, eligibility rules, and time window for every
metric used.

## Workflow

### 1. Frame the decision

Write a short analytics brief covering:

- The product question being answered.
- The user or account segment in scope.
- The time window and comparison baseline.
- The events, funnels, cohorts, or dashboards being used.
- The decision the analysis should support.

### 2. Validate the data

Before interpreting results, check:

- Event naming and whether events mean what the user thinks they mean.
- User identity, account identity, anonymous-to-known merge, and cross-device
  behavior.
- Duplicate events, missing events, backfills, instrumentation changes, and app
  version changes.
- Filters for employees, test accounts, bots, spam, refunds, and canceled
  accounts.
- Timezone, attribution window, cohort inclusion, and partial-period effects.

Call out any data quality risk that could change the conclusion.

### 3. Diagnose the metric movement

Use the smallest useful breakdown:

- Segment by source, device, platform, geography, persona, plan, account size,
  cohort, app version, entry page, or use case.
- Compare before/after release, campaign, pricing, onboarding, or tracking
  changes.
- Decompose aggregate changes into volume, mix, conversion-rate, and retention
  effects.
- Look for whether the issue is acquisition quality, activation failure,
  engagement decay, conversion friction, monetization mismatch, or retention
  loss.

Prefer one sharp decomposition over many shallow charts.

### 4. Analyze funnels

For funnel work, identify:

- Start event, conversion event, required intermediate steps, and allowed time
  window.
- Step-level conversion, absolute user counts, drop-off counts, and median time
  between steps.
- Biggest drop-off step by both percentage and user volume.
- Segments where the funnel overperforms or underperforms.
- Whether the step is user intent, product friction, technical failure, or
  pricing/trust friction.

Do not optimize a funnel step without checking whether the upstream traffic is
qualified and whether the conversion event represents real value.

### 5. Analyze cohorts and retention

For retention work, specify:

- Cohort definition: signup, first key action, purchase, invite, activation, or
  account creation.
- Return event: app open, session, core action, value-producing action, payment,
  or account-level activity.
- Retention type: classic, rolling, bracketed, unbounded, or account survival.
- Day/week/month intervals and whether partial cohorts are excluded.
- Best and worst cohorts, and the product, channel, or segment differences
  between them.

Look for activation behaviors that predict retention, not only averages.

### 6. Turn findings into experiments

For each actionable insight, propose:

- **Hypothesis**: what behavior should change and why.
- **Audience**: exact segment or cohort.
- **Intervention**: product change, message, lifecycle trigger, pricing change,
  onboarding change, or sales/support action.
- **Primary metric**: the metric that decides success.
- **Guardrails**: metrics that must not degrade.
- **Readout window**: when the experiment can be judged.
- **Decision rule**: ship, iterate, rollback, or investigate.

Prefer experiments that target a diagnosed bottleneck over generic growth ideas.

## Output format

Default to:

1. Analytics brief and assumptions.
2. Data quality checks and caveats.
3. Key metric readout.
4. Funnel, cohort, or segment diagnosis.
5. Actionable insights ranked by expected impact and confidence.
6. Recommended experiments with success metrics and guardrails.
7. Tracking or dashboard fixes needed.

Keep the answer practical, metric-specific, and decision-oriented. Avoid
pretending that dashboard correlations prove causality.
