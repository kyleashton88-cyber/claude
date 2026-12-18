"""Narration for EL-13, EL-14, and EL-15.

Spoken text only. Numbers in the voice are study figures. The word EXAMPLE
marks every worked case. Do not use profit, income, or a win rate.
"""

from __future__ import annotations


def T(kicker: str, title: str, subtitle: str) -> dict:
    return {"type": "title", "kicker": kicker, "title": title, "subtitle": subtitle}


def steps(title: str, lines: list[str], chips: list[str] | None = None) -> dict:
    visual = {"type": "steps", "title": title, "steps": lines}
    if chips:
        visual["chips"] = chips
    return visual


def chart(title: str, points: list[float]) -> dict:
    return {"type": "chart", "title": title, "badge": "EXAMPLE", "points": points}


def columns(left_title: str, left: list[str], right_title: str, right: list[str]) -> dict:
    return {
        "type": "columns",
        "left_title": left_title,
        "left": left,
        "right_title": right_title,
        "right": right,
    }


def checks(title: str, items: list[str]) -> dict:
    return {"type": "checklist", "title": title, "items": items}


def sec(sid, role, title, narration, visual, kind=None, exchange=None, goals=None, items=None) -> dict:
    row = {"id": sid, "role": role, "title": title, "narration": " ".join(narration.split()), "visual": visual}
    if kind:
        row["kind"] = kind
    if exchange:
        row["exchange"] = exchange
    if goals:
        row["goals"] = goals
    if items:
        row["items"] = items
    return row


EL13 = {
    "id": "el-13",
    "title": "Layer Troubleshooting",
    "sections": [
        sec(
            "cold-open",
            "cold_open",
            "Quiet Grid",
            """
            Two grids. One pair. The same hour. One grid is still filling, and the other has not filled since the open.
            The price never left the range you wrote on either page. So the quiet grid is not a stopped market.
            It is a fault in one layer, or on one exchange. The gap may be thinner than the round trip fee.
            A sub account may be short of free margin while the other sub account is full.
            A line may sit under the minimum notional. Funding may debit a futures grid that does not move.
            The alert path may be dead while the orders are still live.
            You need one sequence, and you need to run it on Bybit and on Pionex before you change a number.
            """,
            T("COLD OPEN", "Quiet Grid", "One book is filling. The other book is not. The price is still inside both ranges."),
        ),
        sec(
            "branded-intro",
            "branded_intro",
            "Layer Troubleshooting",
            """
            This is Grid Bot Elite. The lesson is multi exchange troubleshooting for a multi layer book.
            The pictures are drawn for the lesson. They are not a live exchange screen.
            You will use one playbook on Bybit and the same playbook on Pionex.
            Every worked number is an EXAMPLE. Nothing here is a forecast, and nothing here is an instruction to send an order.
            You already know how to write a paper plan. This lesson is what you do when that plan goes quiet on one layer.
            """,
            T("GRID BOT ELITE", "Layer Troubleshooting", "One playbook. Two exchanges. Write the cause before you edit."),
        ),
        sec(
            "goals",
            "learning_goals",
            "Lesson Goals",
            """
            By the end you can run a six step diagnosis without guessing. You can tell a price that left the range from a grid that is truly stuck.
            You can compare a gap with a round trip fee on an EXAMPLE and say which one is wider.
            You can read a margin split across sub accounts, a minimum notional reject, and a funding debit.
            You can walk the same checks on Bybit and on Pionex, and you can write one sentence that names the cause.
            You will also rank two faults when a page shows both, so a missing order is handled before a spacing tweak.
            The rank matters because a grid with no order cannot be cured by a prettier gap.
            """,
            checks(
                "Lesson Goals",
                [
                    "Run the six checks in order",
                    "Compare the gap with the fee",
                    "Read margin, size, and funding",
                    "Walk Bybit and Pionex",
                    "Write the cause in one line",
                ],
            ),
            goals=[
                "Run a six step diagnosis before any edit",
                "Compare a gap with the round trip fee",
                "Read margin, minimum size, and funding",
                "Walk the same checks on Bybit and Pionex",
                "Write the cause in one sentence",
            ],
        ),
        sec(
            "ch-howto",
            "chapter",
            "Diagnose Order",
            """
            The order of the checks is the whole method. If you edit first, you hide the cause, and the next quiet hour looks like a new problem.
            Start with the range. Read the top and the bottom you wrote before this session. Read the last price.
            If the last price is outside that band, the grid is idle because the price left. That is not a stuck bot.
            You do not add lines. You do not move margin. You write that the price left the range, and you stop.
            A new range is a new plan. It is not a repair of the old plan.
            If the price is still inside, go to the second check. Read the status, the last fill time, and the open order count.
            A status that says running, with open orders, and a recent fill, is a live grid that happens to be between trades.
            A status that says running, with no fill for many hours, while the price is still inside, is the case this lesson is for.
            Write the clock time of the last fill. A feeling that it has been quiet is not a record.
            Third, compare the gap with the round trip fee. Count the gaps, not the lines. Twenty one lines make twenty gaps.
            Subtract the lower price from the upper price, and divide by the gaps. That is the step.
            Divide the step by the mid price if you want the step as a share of price.
            Add the fee on the way in to the fee on the way out. That sum is the round trip fee.
            If the round trip fee is wider than the step, a fill cannot clear the cost of the round trip.
            The grid looks idle because the design is tighter than the fee. Adding lines makes the step smaller, so it makes the fault worse.
            Fourth, read the order list for rejects. A minimum notional reject means the quote on that line is below the venue minimum.
            A maximum line count reject means the page refused the grid because there are too many lines.
            Both are size or count faults. Neither one is fixed by restarting the bot.
            Fifth, read free margin on every sub account the book uses. The core sub account can be full while the scalp sub account is under its maintenance need.
            A transfer is a written decision between those two balances. It is not a guess from the total wallet.
            Sixth, and only then, read funding on a futures grid, and read the alert path.
            Funding can debit while the price does not move. A dead alert can sit next to a grid that is still placing.
            Do not restart the bot to wake an alert. A restart can change inventory. The alert is a separate check.
            Here is why this lesson uses three as the study multiple, and why it is a rule of the course rather than a law of markets.
            One times the fee means the round trip consumes the whole step. Two times leaves a thin remainder that one funding debit can erase.
            Three times lets the step absorb the round trip and still have room for a small debit. You may write a stricter multiple on your own card.
            You do not write a looser one inside this lesson, because the worked cases are built on three.
            When the six checks are done, write one sentence. The grid is quiet because of this one cause.
            If you cannot fill the blank, you are not ready to edit a field.
            """,
            steps(
                "Six Checks",
                [
                    "Confirm the price is inside the written range",
                    "Read status, last fill, and open orders",
                    "Compare the gap with the round trip fee",
                    "Read rejects for size and line count",
                    "Read free margin on every sub account",
                    "Read funding, then the alert path",
                ],
            ),
            kind="how_to",
        ),
        sec(
            "ch-example",
            "chapter",
            "Fee Drag",
            """
            This chart is an EXAMPLE. The line is a teaching path, not a forecast. It moves, and then it goes flat.
            The flat tail is the picture of a grid that looks stuck while the price is still inside the band.
            Case one. The lower price is 100 and the upper price is 110. You place 21 lines, so you have 20 gaps.
            The band is 10 price units. Divide by 20 gaps and the step is 0.5. As a share of the lower price, that step is 0.5 percent.
            The fee is 0.05 percent on each side, so the round trip fee is 0.1 percent.
            The step is five times the round trip fee. Fee drag is not the cause in this EXAMPLE.
            If this grid is quiet, you keep going. You look at rejects, margin, funding, and the alert.
            You do not tighten the grid. The design already clears the fee.
            Case two uses the same band and a different count. You place 101 lines, so you have 100 gaps.
            The band is still 10. Divide by 100 and the step is 0.1, which is 0.1 percent of the lower price.
            Keep the round trip fee at 0.12 percent. The fee is now wider than the step.
            In this EXAMPLE the grid looks idle because a small wiggle cannot clear the round trip.
            The chart goes flat in the teaching picture because the path wiggles inside a cost that is wider than the gap.
            The fix on paper is fewer lines, or a wider band, until the step is at least three times the round trip fee.
            Three times 0.12 percent is 0.36 percent. The first case clears that test. The second case does not.
            Case three is a size reject, not a spacing fault. The venue minimum is 5 quote units, and the line is sized at 4.
            The order list shows a reject. The range was fine. The 21 line count was fine. The quote per line was not.
            Halving the capital and keeping the line count will do this. You dropped under the minimum without changing the range.
            Write the reject text next to the line size. Do not write a new range to cure a minimum.
            Case four is funding, and it is still an EXAMPLE. The futures grid is on the side that pays, and the rate is 0.03 percent every eight hours.
            Three events in a day are 0.09 percent. A step of 0.4 percent of price needs more than four of those events before funding equals one gap.
            Write that count. A grid can sit through many events, and the debit can erase the gap even after the fee test passed.
            The chart will not show funding. Funding is a row in the history, not a bend in the price. If you leave it off the card, a quiet day looks like a spacing fault.
            Put the findings on one card. Case one, fee is not the cause. Case two, fee is wider than the gap.
            Case three, the line is under the minimum. Case four, funding can erase a gap that cleared the fee. Only one sentence drives the next edit.
            """,
            chart(
                "Quiet Path",
                [100, 103, 98, 105, 97, 106, 99, 104, 101, 102, 101, 101, 100.6, 101.2, 100.8, 101],
            ),
            kind="worked_example",
        ),
        sec(
            "ch-bybit",
            "chapter",
            "Bybit Checks",
            """
            Open Bybit and use the same six checks. This walkthrough does not tell you to press start, and it does not tell you to press stop.
            Open the trading bot list and select the grid you are diagnosing. Read the bot identity and write it down.
            If you run core, scalp, and opportunity as separate bots, you will do this once per bot.
            Read the status, the upper price, the lower price, and the line count. Compare them with the paper plan.
            A page that does not match the plan is a records fault. Fix the note, or stop the diagnosis until you know which plan is current.
            Read the last fill time on that bot. If the price on the page is outside the upper and lower you just read, write that the price left, and leave the bot alone.
            If the price is inside, open the order history for that bot. Look for a reject, a cancel reason, or a minimum value message.
            Write the exact reason if one is there. A blank history and a running status means you are not done. You still have margin, funding, and the alert.
            Now open the assets for the sub account that bot uses. Read the free balance and the balance reserved by the bot.
            Then open the sub account for the other layer. This EXAMPLE is the teaching split.
            The scalp sub account shows 200 free, and the maintenance need you wrote for that layer is 900.
            The core sub account shows 8000 free. The scalp grid can stop while the core grid still places.
            The finding is a margin imbalance across sub accounts. It is not a bad range.
            You do not pull the core book down to zero to feed the scalp. You write a transfer that leaves the core above its own maintenance need.
            If this bot is a futures grid, open the funding history for the same dates as the quiet period.
            Write the last funding rate and the debit. A debit with no fills is still a real row in the record.
            Last, open the alert setting on the bot, and open the key page if you use a read only key for alerts.
            Read whether the key is still enabled, and whether the last delivery failed. A failed alert does not mean the grid stopped.
            In this Bybit EXAMPLE the sentence you write is: the scalp book is quiet because free margin is 200 against a maintenance need of 900.
            You do not write a new line count. You do not write a new fee story. The other checks did not fail.
            Hold a second Bybit EXAMPLE next to that one, so an alert fault is not confused with a stuck grid.
            The delivery returned an error at ten past two. Open orders are still inside the band, and the last fill was under an hour before the error.
            The grid is not stuck. The alert is stuck. You check the key permission, the clock, and the address the alert uses.
            You write the error time. You do not draw a new range because a message failed.
            Close the page without an edit if you are only diagnosing. The edit, if you make one later, is a separate decision on paper.
            """,
            steps(
                "Bybit Page",
                [
                    "Open the bot and do not press stop",
                    "Match range and line count to the plan",
                    "Read the order history for a reject",
                    "Compare free margin on each sub account",
                    "Write the last funding debit",
                    "Check the alert and the read only key",
                ],
                ["BYBIT"],
            ),
            kind="walkthrough",
            exchange="Bybit",
        ),
        sec(
            "ch-pionex",
            "chapter",
            "Pionex Checks",
            """
            Now open Pionex and refuse to invent a new method. The buttons are in different places. The six facts are the same.
            Open the bots list and select the grid. Write the bot identity. Do not press stop while you are only reading.
            Read the status, the upper price, the lower price, and the grid count. Put those four next to the paper plan.
            If they differ, the plan and the page have drifted. You diagnose the page you actually have, and you mark the drift.
            Read the last transaction time inside the bot. If the mark price is outside the band on the page, write that the price left, and stop this diagnosis.
            If the price is inside, open the transaction list. Look for a skipped line, a failed placement, or a note about a minimum amount.
            A skipped line with a minimum note is the same fault as the size reject in the EXAMPLE, even if the word on the page is different.
            Write the amount the page wanted and the minimum the page stated. The gap between those two numbers is the finding.
            Then read the investment figure on the bot and the wallet balance that bot can use.
            A futures grid and a spot grid do not share one pile of quote just because they sit in the same login.
            Compare this bot with the other layer, the same way you compared sub accounts on Bybit.
            If one bot is reserved up to its maintenance need and the other still has free quote, the quiet bot may be the thin one.
            For a futures grid, open the funding record in the bot detail for the quiet dates. Write the last debit.
            Funding is not a fill. If you file it as a fill, the next lesson's books will not check.
            Then open the notification switch for that bot. Read whether it is on, and read the time of the last successful notice.
            If the switch is off, the grid can still be placing. You turn the question into a written note. You do not rebuild the grid to test a switch.
            Here is the Pionex EXAMPLE. The spot grid has a step of 0.15 percent of price. The round trip fee is 0.2 percent.
            The fee is wider than the step. The finding is fee versus spacing. You do not add grids.
            On paper you widen the step, or you leave the bot off until the step is at least three times 0.2 percent, which is 0.6 percent.
            The sentence you write is: this Pionex grid is quiet because the round trip fee is wider than the gap.
            Same card as Bybit. Different venue. One cause. No second cause mixed into the sentence.
            One more Pionex EXAMPLE, because a count error feels like a spacing error and is not.
            The page refuses the grid. The line count you typed is above the maximum that bot will accept.
            You had planned a large count on a narrow band. The page stops at its own maximum. That is a count fault.
            On paper you cut the count, you recompute the gaps, and you run the fee test again.
            You do not open a second bot on the same band to sneak past the maximum. Two bots on one band double the inventory question, and they do not repair the count.
            """,
            steps(
                "Pionex Page",
                [
                    "Open the bot and do not press stop",
                    "Match the band and the grid count",
                    "Read transactions for a skipped line",
                    "Compare the bot balance with the other layer",
                    "Write the funding debit on a futures grid",
                    "Read the notification switch last",
                ],
                ["PIONEX"],
            ),
            kind="walkthrough",
            exchange="Pionex",
        ),
        sec(
            "ch-pitfalls",
            "chapter",
            "Common Misses",
            """
            The misses are predictable, and each one has a check that would have caught it.
            The first miss is treating a price outside the range as a stuck bot. The check is the first step. Read the band before you read anything else.
            If you skip it, you will tighten a grid that is idle for a reason you already wrote down.
            The second miss is adding lines when the fee is already wider than the gap. More lines make more gaps, and more gaps make a smaller step.
            The check is the division. Step, then round trip fee, then the multiple. If the multiple is under three, you do not add a line.
            The third miss is moving margin from the wrong sub account. The core book can look rich in the total wallet and still be the only cash that keeps the core grid above maintenance.
            The check is two balances, not one. Write free margin and the maintenance need for each layer before you write a transfer amount.
            The fourth miss is ignoring funding because the price looks flat. A futures grid can pay funding every cycle with no fill at all.
            The check is the funding row for the quiet dates. If you do not see a row, you have not finished the futures check.
            The fifth miss is restarting the bot because an alert did not fire. The restart can place inventory again and can change the average.
            The check is the alert path on its own. Key enabled, switch on, last delivery time written down.
            The sixth miss is reading only one exchange when the layer lives on the other. A Bybit core that is healthy does not tell you the Pionex scalp is healthy.
            The check is the bot identity list. Every live bot gets the six steps, including the one you think is fine.
            The seventh miss is a line count cap. Some pages refuse a grid above a maximum number of lines.
            That error is a count error. The paper fix is fewer lines and a wider step, then the fee test again.
            The eighth miss is splitting capital in half and falling under the minimum notional. The range did not change. The quote per line did.
            The check is the reject text next to the line size, which is case three in the EXAMPLE.
            If two checks fail, you still write them as two sentences. You do not blend a fee fault and a margin fault into one edit.
            Fix the cause that stops orders from existing before you tune the cause that changes how they are spaced.
            A minimum reject means there is no order. A tight gap means the order cannot clear the fee. No order comes first.
            """,
            columns(
                "Check First",
                [
                    "Price still inside the band",
                    "Step at least three times the fee",
                    "Free margin on each sub account",
                    "Funding row for the quiet dates",
                    "Alert path checked on its own",
                ],
                "Common Miss",
                [
                    "Editing a grid that left the range",
                    "Adding lines until the gap dies",
                    "Draining core margin for a thin book",
                    "Ignoring funding on a flat price",
                    "Restarting the bot to wake an alert",
                ],
            ),
            kind="pitfalls",
        ),
        sec(
            "ch-recap",
            "chapter",
            "Diagnostic Card",
            """
            Build the card while the pages are still open. Six lines, one bot, then the next bot.
            Line one, price inside or price outside. Line two, last fill time and open order count.
            Line three, step, round trip fee, and the multiple. Line four, reject text or none.
            Line five, free margin and maintenance need for this sub account, and the same pair of numbers for the other layer.
            Line six, funding debit or not a futures grid, and the alert state.
            Under the six lines, one sentence. Name the venue, the layer, and the single cause.
            Use the three EXAMPLE findings as the only shapes that sentence may take, unless a check showed something else just as specific.
            Shape one. The fee is not the cause, because the step is a clear multiple of the round trip.
            Shape two. The fee is wider than the gap, so you will not add lines.
            Shape three. The line is under the minimum, so you will not draw a new range to hide it.
            The Bybit scalp sentence and the Pionex spacing sentence from this lesson are filled examples of that last line.
            Read them back and notice they do not mention a second fault. That is the discipline.
            If your real page shows two faults, you write two sentences and you rank them. No order first. Then a step that cannot clear the fee. Then margin. Then funding. Then the alert.
            Rank the sentence if two faults show up. A price outside the range stops the card. A missing order, from a reject or a minimum, comes next.
            A step that loses to the fee comes after that. Margin comes next. Funding comes next. The alert is last, because a dead alert does not stop a fill.
            Take this card into the next lesson. The records lesson starts from a named bot and a named cause, not from a pile of exports.
            If you export before you know which bot was quiet, you will tag the healthy bot and miss the row that explains the silence.
            Fold the card once. The range is on the outside. The one sentence cause is on the inside, where you will see it before you edit.
            """,
            checks(
                "Diagnostic Card",
                [
                    "Price inside or outside",
                    "Last fill and open orders",
                    "Step versus round trip fee",
                    "Reject text or none",
                    "Margin on every sub account",
                    "Funding, then the alert",
                ],
            ),
            kind="mini_recap",
        ),
        sec(
            "recap",
            "recap_checklist",
            "Recap Checklist",
            """
            Read this list out loud before you leave. The price is checked against the written range first.
            The gap is compared with the round trip fee, and a tight gap is not treated by adding lines.
            Rejects are read for minimum size and for line count. Free margin is read on every sub account, not from the total wallet.
            Funding is written for a futures grid, and the alert path is a separate check from the grid itself.
            Bybit and Pionex both got the same six steps. The card ends with one sentence that names one cause.
            If you remember only the rank, remember this. No order first, then a gap that loses to the fee, then margin, then funding, then the alert.
            Say the venue and the layer in that sentence, or the next person who reads the card will not know which bot you mean.
            """,
            checks(
                "Recap Checklist",
                [
                    "Range before any other check",
                    "Gap compared with the round trip fee",
                    "Rejects read for size and count",
                    "Margin read on every sub account",
                    "Funding and the alert kept apart",
                    "One cause written for each bot",
                ],
            ),
            items=[
                "The range is checked before any edit",
                "The gap is compared with the round trip fee",
                "Rejects are read for size and line count",
                "Free margin is read on every sub account",
                "Funding and the alert are separate checks",
                "Bybit and Pionex both use the six steps",
                "One sentence names a single cause",
            ],
        ),
        sec(
            "outro",
            "outro",
            "Lesson Close",
            """
            You can now tell a quiet grid from a price that simply left the range. You can show the fee against the gap, the thin sub account, the line under the minimum, the funding debit, and the dead alert.
            The next lesson takes the bot identity on your card and turns the fills, the fees, the funding, and the transfers into a month that can be checked.
            Keep the card. Do not start an export until the cause line is filled.
            You are not behind if the sentence took a while. A slow sentence is the point. A fast edit is how the quiet grid stays quiet.
            That is the close of this lesson.
            Educational content only, not financial advice.
            """,
            T("NEXT", "Lesson Close", "Keep the diagnostic card. The next lesson is the record of the month."),
        ),
    ],
}

from el14_copy import EL14  # noqa: E402
from el15_copy import EL15  # noqa: E402

LESSONS = [EL13, EL14, EL15]
