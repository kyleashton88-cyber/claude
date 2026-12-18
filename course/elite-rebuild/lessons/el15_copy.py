"""EL-15 narration. Imported from the bottom of lesson_copy.py."""

from lesson_copy import T, chart, checks, columns, sec, steps

EL15 = {
    "id": "el-15",
    "title": "Capstone Assessment",
    "sections": [
        sec(
            "cold-open",
            "cold_open",
            "Paper Plan",
            """
            You can diagnose a quiet grid, and you can make a month check to zero. Neither skill is the whole deployment.
            A full paper plan names the regime, the three layers, both exchanges, the spacing, the liquidation distance, the cap, the kill switch, the recovery, and the records path.
            Mastery Lab 8 asked you to draft those pieces off the public list. This lesson puts them on one page and scores the page.
            The score is one hundred points. The money in the pictures is an EXAMPLE. No order is sent from this lesson.
            Bring the diagnostic card and the month folder. The page you score has to point at both, or the last two rows are only titles.
            """,
            T("COLD OPEN", "Paper Plan", "Eight lab prompts, one page, and a score you can defend."),
        ),
        sec(
            "branded-intro",
            "branded_intro",
            "Capstone Assessment",
            """
            This is Grid Bot Elite. This is the capstone. The pictures are drawn for the lesson.
            You will walk one paper deployment that uses Bybit and Pionex together, then you will grade it on the rubric.
            The rubric has nine rows. Eight of them are the hidden lab. The ninth is the written role of each exchange.
            Every figure is an EXAMPLE. The band names are study labels, not a grade from an exchange.
            You can pause the feeling that the page is done. The score tells you whether it is done. The feeling does not.
            """,
            T("GRID BOT ELITE", "Capstone Assessment", "Build the page. Then score the page. Do not send an order."),
        ),
        sec(
            "goals",
            "learning_goals",
            "Lesson Goals",
            """
            By the end you can select a regime from evidence you write down, and you can size Core, Scalp, and Opportunity so the shares sum to one.
            You can give Bybit and Pionex each a role, compute a fourteen period A.T.R. step in both arithmetic and geometric form, and write a liquidation distance with a buffer.
            You can set a portfolio cap, name kill switch triggers, plan the recovery, and point at the records path from the last lesson.
            You can score that page on the one hundred point rubric and say which rows lost points.
            You will use the same EXAMPLE numbers as the build in sheet, so a cell and a sentence can be checked against each other.
            If they disagree, the page is wrong, even when the sentence sounds confident.
            """,
            checks(
                "Lesson Goals",
                [
                    "Name the regime from evidence",
                    "Size the three layers",
                    "Give each exchange a role",
                    "Write spacing and liquidation",
                    "Score the page out of 100",
                ],
            ),
            goals=[
                "Select a regime and show the evidence",
                "Size Core, Scalp, and Opportunity across both exchanges",
                "Calculate ATR spacing and a liquidation buffer",
                "Set caps, kill switches, and a recovery",
                "Grade the plan on the 100 point rubric",
            ],
        ),
        sec(
            "ch-howto",
            "chapter",
            "Paper Deployment",
            """
            Do the page in the same order as the rubric, so a missing row is obvious. You are on paper. You do not open a live order while you score.
            Row one is the regime. Write range or trend, and write the evidence. In this course the study rule is simple.
            Take the last fourteen true ranges, average them, and call that the A.T.R. If the last close sits inside a band of two A.T.R. around the mean of the recent closes, you may call the regime range.
            If the close sits outside that band, you call it trend, and you do not start a new grid on this page. A trend note is a complete regime row. It is not a failure.
            Row two is capital. Write the paper total, the idle buffer share, and the three layer shares of what remains. The three shares must sum to one.
            Idle cash is not a layer. It sits off the grids so a fee, a funding debit, or a transfer does not have to come out of a live line.
            Row three is the exchange role. Bybit is one venue. Pionex is the other. Write which layers live on which venue, as shares of that layer, and write why in one line.
            A reason can be the bot you already run, the contract type, or the sub account you can actually read. A blank reason is a lost point even if the share is filled.
            Row four is spacing. Compute the arithmetic step and the geometric ratio for the same upper and lower prices. Then compare the arithmetic step with three times the round trip fee.
            If the step loses that test, you widen it before you go on. You already know that adding lines makes this worse.
            Row five is liquidation distance for any layer that uses leverage. Write the EXAMPLE approximation, the distance as a share of entry, and the extra buffer share you set aside in cash.
            The buffer is not a change to the venue's price. It is cash. Say that on the page or the row is wrong.
            Row six is the cap and the buckets. Correlation inputs are numbers you type for the study. They are not a measured law.
            Same bucket means 0.80 or higher. If that bucket's notional is over the cap, the row is not finished until you cut or you rewrite the cap and defend it.
            Row seven is the kill switch. Three triggers, each with a direction and a number. Price leave, free margin, and a daily debit share are enough.
            Row eight is recovery. What you do after a trigger, in order, on paper. Row nine is the records path. Name the folder, the day of the month, and the five buckets.
            If row nine says you will remember the fills, the row fails. Memory is not a path.
            Write the evidence for the regime in numbers, not in a mood. Last close, mean of the closes you used, A.T.R., and the band of two A.T.R.
            If the close is inside, the word is range. If it is outside, the word is trend, and the rest of the page can still be drafted as a plan you will not start.
            Idle cash needs its own sentence. It is the share you refuse to deploy so a fee or a funding debit has a home that is not a live line.
            In the EXAMPLE the idle share is fifteen percent of the paper total. If you cannot say where that cash sits, the buffer is a wish.
            """,
            steps(
                "Nine Rows",
                [
                    "Regime, with the evidence beside it",
                    "Layer shares that sum to one",
                    "A written role for each exchange",
                    "Arithmetic and geometric spacing",
                    "Liquidation distance and a cash buffer",
                    "Cap, triggers, recovery, and records",
                ],
            ),
            kind="how_to",
        ),
        sec(
            "ch-example",
            "chapter",
            "Spacing Math",
            """
            This chart is an EXAMPLE. The line is a teaching path inside a band. It is not a forecast.
            The capital EXAMPLE matches the build in sheet, so you can point at the same cells. The paper total is ten thousand.
            Idle cash is fifteen percent of that total. What remains is the deployable capital.
            Core takes sixty percent of the deployable capital. Scalp takes twenty five percent. Opportunity takes the rest, and the three shares sum to one.
            Add the idle cash back and you return to the paper total. The share status is OK, and the balance status is balanced.
            Primary exchange in this EXAMPLE is Bybit. Secondary is Pionex.
            Most of the core book stays on Bybit. The rest of core goes to Pionex. Scalp is split evenly across the two venues.
            Opportunity keeps a smaller share on Bybit and the larger share on Pionex. The sheet shows each slice. You do not have to add them out loud if the total cell already matches.
            Now the spacing EXAMPLE. The upper price and the lower price are on the sheet. Nine lines make eight gaps. Divide the band by those gaps to get the arithmetic step.
            Divide the step by the mid price. You get a bit over one percent. The round trip fee is a small fraction of that step.
            The multiple is well above three. The gap clears the fee test. You do not add lines.
            The geometric ratio uses the same band and the same eight gaps. The sheet shows it. The geometric step is a little over one percent, close to the arithmetic step on this band.
            You write both. Arithmetic is a constant price step. Geometric is a constant share. They are close here because the band is not huge. On a wider band they pull apart, and you must say which one the bot will actually use.
            The fourteen period A.T.R. on the teaching path is about 76 price units, near 3.8 percent of the last close. You use it as evidence for the regime row, not as a second step unless you say so.
            If you set the gap from A.T.R. instead, a quarter of that 3.8 percent is about 0.95 percent. Three times the fee is 0.36 percent. The wider study rule would be 0.95 percent, which is still under the 1.25 percent step you already wrote.
            The page stays with the 1.25 percent step. You show the comparison so a reader can see you did not skip it.
            Now the distance, because this is the number people round away. Entry is two thousand. Leverage is three. Maintenance is half of one percent. The side is long.
            The study price lands near thirteen forty. The distance is about one third of the entry. A five percent cash buffer sits beside that price and does not move it.
            The cap EXAMPLE is the other number people leave unfinished. The same bucket is above the cap. The row is over.
            You cut a duplicated pair, or you rewrite the cap and defend the new number in one sentence. You do not leave both figures on the page and hope the score will ignore them.
            """,
            chart(
                "Range Path",
                [1900, 1960, 1920, 2010, 1940, 2060, 1980, 2080, 1970, 2040, 1990, 2020, 2000, 2030, 2010],
            ),
            kind="worked_example",
        ),
        sec(
            "ch-bybit",
            "chapter",
            "Bybit Setup",
            """
            Put the Bybit half of the page into words you could read on the bot screen, still without sending anything.
            Core on Bybit is the large slice in this EXAMPLE. Write the pair, the upper price, the lower price, and the line count from the spacing row.
            Write spot or futures in the role line. If you choose futures, the liquidation row becomes required, not optional.
            The liquidation EXAMPLE uses an entry near two thousand, leverage of three, and a thin maintenance share. The study approximation is on the sheet.
            The distance is about one third of the entry. The extra buffer is cash, a few percent of notional, and it is not a tweak to that price.
            On a notional near the core slice, write the initial margin, the maintenance, and the buffer cash on three lines.
            You do not write only the distance and call the buffer done.
            Kill switch on this Bybit core, as numbers. Above, if price leaves the band by one A.T.R. beyond the upper or the lower.
            Below, if free margin on that sub account falls under 20 percent of the maintenance need you wrote. Above, if the day's closed debit passes 2 percent of that layer's capital.
            Recovery, in order. Cancel on paper. Do not reverse. Write the cause with the six checks from the troubleshooting lesson.
            Wait fourteen closes, one A.T.R. window, before a new paper plan. Resize from the allocator. Do not reuse the old line size if the notional changed.
            Records path. The Bybit folder, the bot identity, the five buckets, the day of the month you already chose. The end wallet becomes next month's start.
            Read this slice back as if you were the reviewer. Role, numbers, trigger, recovery, folder. If one is missing, the Bybit points are not yours yet.
            Say it in one breath so you can hear a hole. Name the Bybit core slice, the band, the line count, the step, and that the fee multiple clears three.
            Futures only if you wrote the liquidation price and the cash buffer. Triggers sit one A.T.R. outside the band, or when free margin is thin against maintenance, or when the day's debit is large against that layer.
            Recovery is cancel, write the cause, wait fourteen closes, resize. The folder is named. If you stumble, the stumble is the missing cell.
            Nothing on this page is a reason to press start. The capstone is the page.
            Leave the Bybit order ticket closed. A screenshot of a filled form is not required, and a submitted form is out of bounds for this lesson.
            The reviewer should be able to type the band, the lines, and the triggers from your page alone.
            """,
            steps(
                "Bybit Slice",
                [
                    "Write pair, band, lines, and spot or futures",
                    "If futures, write the liquidation distance",
                    "Set aside the buffer as cash",
                    "Three triggers, each with a number",
                    "Recovery waits one ATR window",
                    "Name the Bybit folder and the bot identity",
                ],
                ["BYBIT"],
            ),
            kind="walkthrough",
            exchange="Bybit",
        ),
        sec(
            "ch-pionex",
            "chapter",
            "Pionex Setup",
            """
            The Pionex half uses the same rows. Do not copy the Bybit numbers onto it without reading them. The notionals are different.
            In this EXAMPLE each Pionex slice is the part of that layer that did not stay on Bybit. Add the three slices in the sheet before you go on.
            Their sum is the secondary book. The Bybit slices are the primary book. Together the two books are the deployable capital. Idle cash sits in neither book.
            If the two books plus idle cash do not match the paper total, stop and fix the shares before you write a single trigger. A trigger on a book that does not add up is a trigger on a fiction.
            The sheet's balance status is the check. Read it before you feel finished with the split.
            A balanced split is not a reason to feel done. It only means the money on the page agrees with itself.
            Write a role sentence. In this EXAMPLE, Pionex carries the scalp that you want on a separate login from the Bybit core, so a thin scalp cannot be confused with core margin.
            That is a reason. "Because the sheet had a column" is not a reason.
            Spacing on the Pionex scalp does not have to match the core band. If you choose a tighter band, you recompute gaps and you rerun the fee test.
            Here is that recompute as an EXAMPLE. Suppose the scalp band is much tighter than the core band, and you still want the same line count.
            Divide the narrower band by the same gaps. The step share lands only a little above three times the round trip fee.
            The multiple is only a little above three. You may keep it, and you write that it is close. If you add lines, you will fall under three, and the row fails.
            That is why the scalp does not inherit the core's nine lines without this division.
            A tighter band with the same line count makes a smaller step. You already know that can lose to the round trip fee. Write the new multiple on this slice, or keep the core band and say you kept it.
            If any Pionex layer is a futures grid, write its own liquidation distance. Leverage on the scalp is not allowed to inherit the core's leverage without a line that says so.
            The cap row is shared by both venues. The weekly sheet's EXAMPLE puts bitcoin and ether inputs in the same bucket and shows 5700 against a cap of 5000.
            That EXAMPLE is over the cap. On this paper plan you either cut the duplicated pair, or you raise the cap and write why. Leaving the bucket over the cap fails the row.
            Kill switch on Pionex uses the same three shapes, with this bot's numbers. Free margin below 20 percent of its own maintenance need. Not the Bybit figure.
            A cross venue trigger belongs on both slices. If the two marks differ by more than 1 percent for longer than you wrote, you stop adding. You pick the minutes on the page. Ten minutes is the EXAMPLE. It is not a rule of either venue.
            Recovery and records match the Bybit order, with the Pionex folder and the Pionex bot identities. Two folders. One cover note. You do not merge the raw files.
            Read the slice aloud. If you hear yourself say "same as Bybit" without a number, the row is empty.
            Write the Pionex maintenance need next to the free margin trigger, in quote units, not as a share alone.
            A share of 20 percent means nothing until you multiply it by the maintenance need of this bot. That product is the number you will actually look up on the page.
            """,
            steps(
                "Pionex Slice",
                [
                    "Sum the Pionex notionals before you continue",
                    "Write a real reason for the role",
                    "Rerun the fee test if the band changes",
                    "Give a futures layer its own distance",
                    "Resolve the same-bucket cap",
                    "Point at the Pionex folder, not the other one",
                ],
                ["PIONEX"],
            ),
            kind="walkthrough",
            exchange="Pionex",
        ),
        sec(
            "ch-pitfalls",
            "chapter",
            "Score Misses",
            """
            The rubric misses are how a tidy page still loses points. Each one maps to a row.
            A regime with no evidence loses the twelve points, even if the word range is written in a steady hand. The check is the A.T.R. band and the last close, side by side.
            Layer shares that sum to 0.90 look almost done and fail the fourteen point row. The check is the share status cell, not a glance.
            An exchange role with a share and no sentence loses the twelve points for roles. Both venues must be named. One venue is half a row.
            Spacing that shows only the arithmetic step loses part of the fourteen. Geometric is the other half of that row. The fee multiple is required or the row is a picture without a test.
            A liquidation distance with no cash buffer loses the buffer half of that twelve. Saying the venue will handle it is not a buffer.
            A same bucket over the cap, left in place, loses the ten. The EXAMPLE same bucket sits above its cap. That is what an unfinished row looks like.
            Kill switch triggers written as words, with no number and no direction, lose the ten. "I will watch it" is not a trigger.
            Recovery that says you will decide at the time loses the eight. The order is cancel, write the cause, wait fourteen closes, resize from the allocator.
            A records row that does not name the folder and the day loses the eight. You built that path in the last lesson. Point at it.
            One more miss that is not its own row. You score yourself at the maximum because the page exists. The EXAMPLE column on the sheet does not do that.
            The EXAMPLE column totals eighty two. The band is revise the gaps.
            The lost points have names. The layer shares were close and not exact. One spacing mode was missing. The cap stayed over. The records note was thin.
            You can see eighty two and still know the plan is not ready to review.
            Ready for review starts at 90. Under 60 you rebuild the page. Between 60 and 74 you rework it. Between 75 and 89 you revise the gaps you can name.
            """,
            columns(
                "Full Points Need",
                [
                    "Evidence next to the regime",
                    "Shares that sum to one",
                    "Both spacing modes and the fee test",
                    "A number on every trigger",
                    "A folder and a day for records",
                ],
                "How Points Drop",
                [
                    "The word range with no evidence",
                    "A share sum that is only close",
                    "Arithmetic with no geometric ratio",
                    "A trigger with no number",
                    "A note that says you will remember",
                ],
            ),
            kind="pitfalls",
        ),
        sec(
            "ch-recap",
            "chapter",
            "Score The Plan",
            """
            Score your own page now, in the same nine rows, with the maximum points in this order. Twelve, fourteen, twelve, fourteen, twelve, ten, ten, eight, and eight.
            Those maximums sum to one hundred. If your maximum column does not sum to one hundred, you are on a different rubric. Use this one.
            Cap each self score at the maximum for that row. A twelve on a ten point row is still a ten. The sheet does that with a formula so the total cannot pass one hundred by optimism.
            Then read the band. Ninety and above, ready for review. Seventy five to eighty nine, revise the gaps. Sixty to seventy four, rework the plan. Under sixty, rebuild on paper.
            The EXAMPLE total of 82 sits in revise the gaps. Say the four rows that lost points before you say the total. The total without the rows is a compliment, not a review.
            Those four rows, again, so the score is a list and not a mood. The layer shares were not exact. One spacing mode was missing. The cap was still over. The records note was thin.
            Fixing those four is the revise. You do not add a new indicator to heal a missing folder.
            Mastery Lab 8 is complete when those eight prompts are on the page and scored, and the exchange role row is scored with them.
            If a prompt is still only in your head, the lab is not done, and the capstone is not done. Write it, then score it.
            Ask one question as you finish. Could another person recreate the bot settings from this page without asking you what you meant?
            If the answer is no, the missing sentence is the next edit. Not a new indicator. Not a new venue. The missing sentence.
            When the page passes that question, you still do not press start inside this lesson. A later session, outside this video, is where a live decision would live, and it would live under your own rules and your own qualified advice.
            This score is a study score. It is not permission.
            """,
            checks(
                "Score The Plan",
                [
                    "Nine rows, maximums sum to 100",
                    "Each score capped at its maximum",
                    "Name the rows that lost points",
                    "Read the band before you feel finished",
                    "Another person could recreate the page",
                    "No order is sent from this lesson",
                ],
            ),
            kind="mini_recap",
        ),
        sec(
            "recap",
            "recap_checklist",
            "Recap Checklist",
            """
            Read the page once more. The regime has evidence. The three layer shares sum to one, and idle cash is not pretending to be a layer.
            Bybit and Pionex each have a notional and a reason. Spacing shows an arithmetic step, a geometric ratio, and a fee multiple.
            Any leveraged layer has a liquidation distance and a cash buffer. The cap, the three triggers, the recovery order, and the records folder are filled.
            The EXAMPLE on the sheet scores 82 and says revise the gaps. Your page uses your numbers and the same rubric.
            Do not announce the total until you have named the rows that lost points. A total without those names is not a review.
            """,
            checks(
                "Recap Checklist",
                [
                    "Regime has written evidence",
                    "Layer shares sum to one",
                    "Both exchanges have a reason",
                    "Both spacing modes and the fee test",
                    "Distance, buffer, cap, and triggers",
                    "Recovery, records, and a score",
                ],
            ),
            items=[
                "The regime row shows evidence, not only a label",
                "Core, Scalp, and Opportunity shares sum to one",
                "Bybit and Pionex each have a notional and a reason",
                "Arithmetic, geometric, and the fee multiple are written",
                "Liquidation distance and the cash buffer are separate",
                "Caps, triggers, recovery, and the records path are filled",
                "The score names the rows that lost points",
            ],
        ),
        sec(
            "outro",
            "outro",
            "Lesson Close",
            """
            You have a paper deployment that ties the course together, and you have a one hundred point way to grade it.
            Keep the page with the diagnostic card and the month folder. Those three objects are the elite set this course asked you to hold.
            Change them when the evidence changes. Do not change them because a quiet hour made you impatient.
            If you change the band, you rerun the fee test. If you change the notional, you rerun the allocator. If you change neither, you do not touch the line count.
            That is the close of the capstone. Educational content only, not financial advice.
            """,
            T("CLOSE", "Lesson Close", "The page, the card, and the folder. Educational content only."),
        ),
    ],
}
