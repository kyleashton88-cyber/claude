# Elite Intel Market Check: post template (future posts only)
# v2 — 10 Nov 2026, Stewart-approved: lead with what changed, slim level lines, one funding line, no filename line, CPI/events only under Coming up.
# 22 Nov 2026, 6:10pm AEDT: Stewart approved screen tweaks D and F. See research/SCREEN.md and research/screen.py.
# 14 Dec 2026, 5:07pm AEDT: Stewart asked to "make all fixes to intel for future posting" after the 14 Dec presentability review.
#   Changes: dated as-of line and image footers, one "What changed since last check" heading for AM and PM, plain daily-close wording,
#   no exchange names under Coins screened plus the closing "Past ranges" line, descriptive wording for a DROP-flagged big-four coin,
#   one combined on-chain caution line, the full Coins watched heading, no internal jargon, image order market.png, big-four.png, watched.png.
#   Previous version: POST_TEMPLATE.md.bak-2026-12-14-presentability.

Target length is 300 to 400 words (hard ceiling 450). Fill every {placeholder}. Render the charts from the same snapshot the text quotes. Use one as-of time across the text and all 3 images, and always include the date in it: "as of {h:mm}{am|pm} {D Mon YYYY} Sydney time".

Attach the 3 images in this order: market.png, big-four.png, watched.png.

---

**Market Check · {Day DD Mon} {AM/PM} · as of {h:mm}{am|pm} {D Mon YYYY} Sydney time**

G'day Elite crew,

**What changed since last check**
{Two to four sentences of factual changes only: price vs the example range, any level that broke or held, funding flip, ETF flow change, on-chain change. Name an exchange only if an event there directly affects a covered coin. Otherwise stay exchange-neutral.}
{Use this heading on both the AM and PM runs. Never write "What changed since 8AM" or "What changed since 4PM".}
{Daily-close wording, when the 11am close has come in: "The daily close at 11am today (the 13 Dec UTC candle) is in". Never write "The 11am daily close (13 Dec) is in".}

**Mood:** {One or two plain sentences. **Fear & Greed {value} ({label})**. Funding {mostly positive/negative/mixed}; see market.png. **ETF net flows {date}: BTC {±US$M}, ETH {±US$M}** (say plainly if this is not the previous US trading day). Describe only, no predictions.}

**Big four (example levels; full ranges on big-four.png)**
- BTC ${price}: {inside / above / below} its example range; example invalidation {unchanged / moved to ${stop}}.
- ETH ${price}: same one-line format.
- SOL ${price}: same one-line format.
- XRP ${price}: same one-line format.
- If a big-four coin's latest completed daily close is below its example invalidation, do not reprint the old example range. Write: "{COIN} ${price}: range not active. The latest completed daily close is below the example invalidation, so the previous example range is not in play." You may still give the live price. The label stays until price closes back inside or the levels are re-selected. Keep "example" wording. Education only. Not financial advice.
- If a big-four coin carries an on-chain DROP flag, keep the line descriptive and never write "conditions don't suit a grid". Example: "On-chain flag still on for BTC, so no active example range is shown today (see the pinned guide)." Only use that sentence when the image also shows no active example range for that coin; if the image still shows the range, write "On-chain flag still on for BTC (described in the pinned guide)."
- Do not repeat on-chain cautions inside each bullet. Put one combined line under the list, for example: "On-chain caution stays on for ETH, SOL and XRP."

**Coins watched (example levels; full ranges on watched.png)**
- {COIN} ${price}: one line in the same format. If outside the range, add "this describes where price is, not a signal."
- {COIN}: one line.
- {COIN}: one line.
- Always use this full heading, never "Coins watched (see watched.png)".
- If BTC itself is trending (30-day win() drift30 > 1.0 and ADX14 > 35), publish no rotation picks. Use the empty-state watched card and say "No coin cleared the screen, because BTC itself is trending." The same empty-state applies when every candidate fails gate D (drift30 > 0.8 and ADX14 > 40, or less than about 8% above its example stop). The thresholds above are for choosing coins only; never print them, or any rule code name, in the post.

**On-chain:** {One or two sentences, only if something changed (e.g. watched cluster size, TVL). Otherwise "No notable on-chain change."}

**Coins screened:** 30 large coins checked against {criteria, one line}. {Name any coin that moved onto or off the list, with one short reason.} Past ranges don't guarantee future ones.
{Write "30 large coins". Do not name an exchange here. Name an exchange only where a covered coin is directly affected by that exchange's own announcement, and then only in the section where that news belongs. Always end this section with "Past ranges don't guarantee future ones."}

**News worth knowing**
- {New headline, one line, source}. Covered coins only; skip weakly related stories.
- {New headline, one line, source}.

**Coming up:** {Official scheduled events in Sydney time, one line, e.g. US CPI. Do not repeat these in News.}

New here? The pinned guide explains example ranges, example invalidation, funding, ETF flows and how to read these charts.

Stay disciplined and size sensibly.
Stewart

Example levels only. Education only. Not financial advice.

---

## Checklist before posting (draft stage)
- Word count 300–400 (max 450), excluding this checklist.
- "What changed" is the first section after the greeting, and its heading is exactly "What changed since last check" on both AM and PM runs.
- The as-of line includes the date: "as of {h:mm}{am|pm} {D Mon YYYY} Sydney time". One as-of time, used in the text and on all 3 images.
- Every image footer includes the date, in the same form: "as of {h:mm}{am|pm} {D Mon YYYY} Sydney time".
- Images are attached in this order: market.png, big-four.png, watched.png.
- If the daily close is mentioned, it reads like "The daily close at 11am today (the 13 Dec UTC candle) is in".
- Text numbers match the image numbers.
- Bold only the as-of line, Fear & Greed and the ETF date/print, not every price.
- Funding is one sentence pointing to market.png; no per-coin funding list.
- No image filename line.
- Every level says "example". No profit, win-rate or income claims. No predictions.
- A big-four coin whose latest completed daily close is below its example invalidation is labelled "range not active"; the old example range is not reprinted as a live example.
- A DROP-flagged big-four coin is described, not judged: "On-chain flag still on for BTC, so no active example range is shown today (see the pinned guide)." The phrase "conditions don't suit a grid" never appears.
- On-chain cautions appear once, as one combined line under the big-four list, not repeated in each bullet.
- The Coins watched heading is exactly "Coins watched (example levels; full ranges on watched.png)".
- Rotation picks use the live screen in research/screen.py (gates D and F). Do not hand-pick coins that the screen dropped.
- No internal jargon in member text: never "market-regime gate", "example-stop rule", gate or rule code names (D, F), thresholds or hashes. Say "because BTC itself is trending" instead.
- No how-to steps or glossary. Those belong in the pinned guide.
- "Coins screened" starts with "30 large coins" and names no exchange, unless a covered coin is directly affected by that exchange's own announcement.
- "Coins screened" always ends with "Past ranges don't guarantee future ones."
- Scheduled events appear only under Coming up.
