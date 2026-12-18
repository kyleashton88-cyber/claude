"""EL-14 narration. Imported from the bottom of lesson_copy.py."""

from lesson_copy import T, chart, checks, columns, sec, steps

EL14 = {
    "id": "el-14",
    "title": "Scale Records",
    "sections": [
        sec(
            "cold-open",
            "cold_open",
            "Month Check",
            """
            A busy grid can fill thousands of times in a month. Each fill is a row. Fees are rows. Funding is a row. A transfer is a row.
            If those rows share one column, the month cannot be checked, and a qualified accountant cannot read it.
            The wallet moved. You should be able to explain that move from five buckets, with nothing left over.
            Last lesson you wrote one cause on a card. This lesson starts from that bot identity, not from a blank folder.
            If the card is empty, fill it before you export. Otherwise you will sum the healthy bot and miss the quiet one.
            This lesson is that explanation, on Bybit and on Pionex, at a fill count that is too large to tag by memory.
            """,
            T("COLD OPEN", "Month Check", "Thousands of fills. Five buckets. One check that comes out to zero."),
        ),
        sec(
            "branded-intro",
            "branded_intro",
            "Scale Records",
            """
            This is Grid Bot Elite. The lesson is records at a high fill count.
            The pictures are drawn for the lesson. They are not a tax form, and they are not a filing position.
            You will export from Bybit and from Pionex, separate the buckets, and build a package a qualified accountant can open.
            This lesson is not tax advice. Every worked number is an EXAMPLE.
            You will hear the same check on both venues. A difference of zero is the ready state. A tidy sheet with a leftover difference is not finished.
            """,
            T("GRID BOT ELITE", "Scale Records", "Separate the rows. Check the wallet. Hand over a clean package."),
        ),
        sec(
            "goals",
            "learning_goals",
            "Lesson Goals",
            """
            By the end you can name the five buckets and put each row in only one of them.
            You can export a month from Bybit and the same month from Pionex, including a read only A.P.I. pull when a C.S.V. is capped.
            You can run the wallet check on an EXAMPLE and see a difference of zero.
            You can spot the row that makes the check miss, and you can assemble the package without telling anyone how to file.
            You will map the venue columns once, and you will refuse to sum a file that stopped early.
            The package is what you can hand to a qualified accountant. The lesson still does not tell them, or you, how to file.
            """,
            checks(
                "Lesson Goals",
                [
                    "Sort every row into one bucket",
                    "Export Bybit and Pionex",
                    "Run the wallet check",
                    "Find a difference that is not zero",
                    "Build the accountant package",
                ],
            ),
            goals=[
                "Separate realised results, fees, funding, and transfers",
                "Export the month on Bybit and on Pionex",
                "Reconcile the wallet to a difference of zero",
                "Find the row that breaks the check",
                "Prepare a package for a qualified accountant",
            ],
        ),
        sec(
            "ch-howto",
            "chapter",
            "Export Order",
            """
            High fill count is a sorting problem before it is a maths problem. You do not read four thousand rows. You give each row a type, and you sum the types.
            The five buckets are the whole method. Bucket one is the realised result. That is the closed grid figure on fills that finished a round trip, or the closed figure the bot reports for those fills.
            It is not a hope, and it is not the move in coins you still hold. Bucket two is trading fees. Every fill can carry one. Sum them. Do not bury them inside the result.
            Bucket three is funding fees. A futures grid can show funding with no fill. That row is funding, even when the price did not move.
            Bucket four is transfers in. Bucket five is transfers out. A move between your own sub accounts is a transfer. It is not a result.
            A deposit from outside is a transfer in. A withdrawal is a transfer out. If you drop a transfer into the result column, the wallet check will lie, and the lie will look like the grid did something it did not do.
            There is a list that is not a sixth bucket. Coins still inside the grid are inventory. You write the inventory. You do not add a quote value change on that inventory to the realised result.
            The result column waits until a fill closes. That rule keeps an open grid from being described as a finished month.
            Do the export in this order, on each exchange, for each bot identity on the diagnostic card. Copy the bot identity first.
            Set the date window to the month, and use the same window on every file. A fee file that ends a day early will break the check by exactly that day.
            Export trades, export funding if the bot is a futures grid, and export transfers. If the C.S.V. stops early because the page caps the rows, stop and use a read only A.P.I. key for the same bot and the same dates.
            A capped file that you treat as complete is the most common reason a busy month will not check.
            Name every file with the venue, the bot identity, the bucket, and the month. Do not mix two bots in one sum.
            When the files exist, sort by type and sum. Then run the wallet check, which the next picture walks as an EXAMPLE.
            Map the venue columns before you sum anything. A column called fee is trading fees. A column called funding is funding fees.
            A column called realised, closed, or matched is only a candidate for the result bucket. Spot check it, because some exports mix a fee into that column.
            A column called transfer, deposit, or withdraw is never a result. Write the map at the top of the tag sheet, one line per venue, and reuse it next month.
            Sub accounts need their own rows in that map. A move from the core sub account to the scalp sub account is a transfer out of one bot and a transfer in to the other.
            If you only export the login total, that move disappears, and both bots fail the check by the same amount in opposite directions.
            That pair of misses is useful. It tells you the transfer exists. Find it before you edit a result.
            Pick one day each month, after the last funding event you care about, and do not change the day because a week was busy.
            A moving window cannot be compared with last month's package.
            """,
            steps(
                "Five Buckets",
                [
                    "Realised result on closed fills only",
                    "Trading fees, summed on their own",
                    "Funding fees, even with no fill",
                    "Transfers in, including deposits",
                    "Transfers out, including withdrawals",
                    "Inventory listed, not added to the result",
                ],
            ),
            kind="how_to",
        ),
        sec(
            "ch-example",
            "chapter",
            "Wallet Check",
            """
            This chart is an EXAMPLE. It is a teaching picture of a running balance, not a forecast and not a promise.
            The line steps up on a closed result, steps down on fees, and steps again on a transfer. Read it as buckets, not as a story about the future.
            The numbers are an EXAMPLE. Start of month wallet, 10000. End of month wallet, 10350.
            Realised result, 520. Trading fees, 90. Funding fees, 40. Transfers in, 0. Transfers out, 40.
            Add the start to the result, subtract both fees, add transfers in, and subtract transfers out.
            Do that on the sheet, one bucket at a time. You land on the end wallet. The difference is zero. In this EXAMPLE the month checks.
            Notice what you did not do. You did not call the 520 a reason to raise the line size. The check only says the rows explain the wallet.
            Now break it on purpose, still as an EXAMPLE, so you can see a miss. Move 15 from transfers out into the result.
            The result column rises by that mistag, and transfers out falls by the same mistag.
            The wallet does not move. The difference is twice the mistag, because you added it and you also stopped subtracting it.
            That is the teaching point. A single mistyped bucket does not always miss by the size of the row. It misses by the way the check uses the bucket.
            You do not force the columns until the difference is zero. You find the 15. In this EXAMPLE it is a transfer that was typed as a result.
            Add a second month so a down month is not a surprise. This is still an EXAMPLE. The start is 10350, the prior end.
            The realised result is a debit of 40, so you write negative 40. Trading fees are 30. Funding fees are 18. Transfers in are 0. Transfers out are 0.
            The check is 10350 minus 40 minus 30 minus 18, which is 10262. If the wallet ends at 10262, the difference is zero.
            A negative result is allowed. It is still a result. You do not hide it inside the fee columns to make the sheet look calm.
            You also do not raise the next line size to chase it. Line size is rewritten only from the capital you still have, on the allocator page, in a later session.
            A second miss, still an EXAMPLE. The trade file has 4000 fills and the page capped the C.S.V. at 1000 rows.
            You summed 1000 fees and called the month done. The missing 3000 fees make the check fail by the fee total on those rows.
            The fix is not a new formula. The fix is the read only pull for the same dates, then a new sum.
            Spot check ten rows after every sum. Ten rows will not prove four thousand, and they will catch a column that was mapped to the wrong bucket.
            """,
            chart(
                "Running Balance",
                [10000, 10240, 10150, 10110, 10340, 10250, 10210, 10170, 10350],
            ),
            kind="worked_example",
        ),
        sec(
            "ch-bybit",
            "chapter",
            "Bybit Export",
            """
            Open Bybit. Do this once per bot identity, not once per login. A login can hold core, scalp, and opportunity as separate bots.
            Open the trading bot list and copy the bot identity onto the file name before you export anything.
            Set the dates to the month you chose. Read the upper and lower dates back to yourself. A wrong year is a common miss, and it will not look wrong in the sum.
            Open the trade history for that bot and export the C.S.V. If the bot filter is easy to miss, export the account history and keep only the rows that carry that bot identity.
            Write down the row count the page claims, and the row count in the file. If they differ, the file is capped or the filter dropped rows.
            Open the funding history when the bot is a futures grid. Export the same dates. Funding rows often have no trade identifier that looks like a fill. That is expected. They still go in the funding bucket.
            Open the asset history for transfers. Include internal moves between sub accounts, deposits, and withdrawals. Tag direction. In and out are different buckets.
            If any C.S.V. stops early, open the key page and use a key that can read and cannot send. Request the same bot and the same dates.
            Save that pull next to the C.S.V. and write which file you will actually sum. Do not sum both, or you will double the fees.
            This Bybit EXAMPLE uses the check you already saw. Bot identity written down. Result 520. Trading fees 90. Funding 40. Transfer out 40. Start 10000. End 10350. Difference zero.
            You are not finished on Bybit until the other layer's bots have their own files. A healthy core export does not explain a quiet scalp bot.
            Put the diagnostic card's cause sentence in the note for that bot. The accountant package is easier to read when the quiet bot is labeled.
            If the bot was quiet because of margin, the transfer you write this month must show up in the transfer buckets, or the cause and the books will disagree.
            A cause that says you moved margin, and a sheet with no transfer, means one of those two notes is wrong. Find which one before you close the folder.
            Do not rename columns to sound like a tax line. Keep the venue's words in the raw file, and map them in a second sheet.
            The raw file stays untouched. If you edit it, you cannot show where a number came from.
            Keep four columns in the tag sheet even when the export has forty. Time, bot identity, type, and amount. The rest can wait in the raw file.
            Sort by type and sum the amounts. Then sort the fee rows by size and read the five largest.
            A fee larger than the fill beside it is a mapping error, not a busy day.
            On a futures bot, confirm the funding debit is not also inside the trade file. If the same debit appears twice, remove it from the tag sheet only, and write the reason on the check line.
            """,
            steps(
                "Bybit Files",
                [
                    "Copy the bot identity into the file name",
                    "Export trades for the same month",
                    "Compare the page count with the file count",
                    "Export funding on a futures grid",
                    "Export transfers, deposits, and withdrawals",
                    "Use a read only key if the file is capped",
                ],
                ["BYBIT"],
            ),
            kind="walkthrough",
            exchange="Bybit",
        ),
        sec(
            "ch-pionex",
            "chapter",
            "Pionex Export",
            """
            Open Pionex and keep the five buckets. Do not invent a Pionex version of the check. The pages differ. The arithmetic does not.
            Open the bots list, select the grid, and copy the bot identity into the file name. Read the investment figure and write it next to the identity.
            That figure is not the realised result. It is the quote assigned to the bot. Treating it as a result is a miss you will catch in the pitfalls.
            Open the transaction list inside the bot for the month. Export it, or copy it if the page offers no file. Write the row count.
            A busy spot grid can paginate. If you stop on the first page, the check will fail by every fee on the later pages.
            When the list is capped, use a read only A.P.I. key for that bot and those dates, the same rule as on Bybit.
            For a futures grid, open the funding record in the bot detail and export the same month. Funding is its own bucket even if the transaction list already shows fills.
            Open the wallet history for deposits, withdrawals, and moves between bots. A move from the spot wallet into a bot is a transfer, not a fill.
            Tag it. If the bot's investment rose because you added quote, that add is a transfer in. It is not a closed result.
            This Pionex EXAMPLE is a small month so the arithmetic stays visible. Start 2000. Realised result 80. Trading fees 25. Funding fees 0, because this one is a spot grid.
            Transfers in 100. Transfers out 0. The check is 2000 plus 80 minus 25 plus 100, which is 2155.
            If the wallet ends at 2155, the difference is zero. If the wallet ends at 2055, you added the 100 in the sheet and the wallet does not show it, or the reverse.
            You look for the transfer before you look for a new fee theory. Transfers are the usual reason two exchanges will not match a story you told from fills alone.
            Count the pages before you leave the transaction list. If the page shows a count, write it down. If it does not, follow the dates until they leave the month, and write the last row you kept.
            A bot investment that rose needs a matching transfer in. Otherwise the main wallet and the bot wallet will disagree.
            Treat those two balances as two numbers that must each be explained. Their sum is what you compare with the five buckets.
            Save the Pionex files beside the Bybit files. One folder for the month. One subfolder per venue. One note per bot identity.
            Do not merge the venues into one C.S.V. before the check. Run the check per bot, then a second check on the sum of wallets, so a miss points at one bot.
            When both checks are zero, write the two zeros on the cover note. A zero on the sum with a miss on one bot is not a pass. You already saw how two opposite misses can hide inside a blend.
            """,
            steps(
                "Pionex Files",
                [
                    "Copy the bot identity and the investment",
                    "Export the month, including later pages",
                    "Pull the read only feed if the list caps",
                    "Export funding on a futures grid",
                    "Tag adds to a bot as transfers",
                    "Check each bot before you add the wallets",
                ],
                ["PIONEX"],
            ),
            kind="walkthrough",
            exchange="Pionex",
        ),
        sec(
            "ch-pitfalls",
            "chapter",
            "Bucket Misses",
            """
            The misses get more expensive as the fill count rises, because you will not see them by eye.
            The first miss is one column for everything. A fee buried in the result makes the result look smaller and hides the cost of a tight gap.
            The check still might hit zero if you only watch the wallet, and you will have learned nothing about the fee. Keep the buckets split even when the total checks.
            The second miss is calling inventory a realised result. Coins sitting on the grid are not closed. A quote move on those coins is not bucket one.
            The check for this is the inventory list. If the list is empty and the bot still holds coins, the list is wrong.
            The third miss is a transfer tagged as a result. You saw it in the EXAMPLE. The difference was not the size of the row alone.
            The check is to read transfers before you read the result, every month, even when you think there were none.
            The fourth miss is summing a capped file. The page said one thousand rows. The bot did four thousand fills. The file is not the month.
            The check is the row count against the page, and a read only pull when they differ.
            The fifth miss is summing the C.S.V. and the A.P.I. pull together. You double every fee. The check fails in the other direction, and the month looks worse than the wallet.
            The check is one sentence on the folder: which file was summed.
            The sixth miss is mixing bots, or mixing Bybit with Pionex, before each bot checks on its own.
            A zero on the blended file can hide one bot that is off by a thousand and another bot that is off the other way.
            The seventh miss is editing the raw export. You will not remember the edit next month.
            The check is a second sheet for tags, and a raw file that still matches the download.
            The eighth miss is handing the folder over with no note, or with a note that tells a qualified person how to file.
            You are not giving tax advice. You are giving raw files, a tag sheet, the check line, the inventory list, and the bot identities.
            A qualified accountant decides what those rows mean in a filing. This lesson does not.
            Copying an on screen total into the sheet, with no rows under it, feels fast and cannot be spot checked. Ten rows need a file.
            If the venue will not give you a file or a read only pull, the package is incomplete. You stop. You do not invent the missing fees.
            """,
            columns(
                "Keep Separate",
                [
                    "Result, fees, and funding",
                    "Transfers in and transfers out",
                    "Inventory, listed on its own",
                    "One file actually summed",
                    "A note that does not give advice",
                ],
                "Common Miss",
                [
                    "One column for every row",
                    "A transfer typed as a result",
                    "Inventory dropped into the result",
                    "A capped file called complete",
                    "A note that tells someone how to file",
                ],
            ),
            kind="pitfalls",
        ),
        sec(
            "ch-recap",
            "chapter",
            "Month Package",
            """
            Build the package the same way every month. Folder name, the month. Inside it, a Bybit folder and a Pionex folder.
            Inside each, one raw set per bot identity, plus the tag sheet, plus the check line. The check line shows start, the five sums, end, and the difference.
            A difference of zero is the only ready state. Anything else stays in the folder as unfinished, with the row you suspect written on the line.
            Add the inventory list. Add the diagnostic card if a bot was quiet, so the reader knows which bot had a cause sentence.
            Add a cover note in plain words. These files are study records from the grids. They are not a filing position. Please treat them as source rows.
            That note protects you and it respects the person you hire. You do not write a suggested outcome. You do not write a rate. You do not write what you think is owed.
            This lesson is not tax advice. A qualified accountant, or another qualified professional your situation requires, reads the package.
            If you have no such person yet, the package still waits. You do not file from a lesson.
            Spot check is part of the package. Ten rows, mixed across buckets, with the raw line beside the tag. If one of the ten is in the wrong bucket, you retag the type, not just that row.
            The cover note can be six lines. Venue and month. Bot identities. Which file was summed. The check line with the difference. Where the inventory list sits.
            And the sentence that this package is not a filing position. If you need a seventh line, it is only the name of the qualified person you will ask.
            You still do not write the answer you hope they will give.
            Store the folder where you can open it next month. The next check starts by copying the end wallet into next month's start. If those two numbers differ, you stop and repair last month before you touch the new one.
            The build in sheet has a twelve month page that does this arithmetic for study. The prefilled cells are an EXAMPLE. Your package uses your rows.
            """,
            checks(
                "Month Package",
                [
                    "Raw files left untouched",
                    "Tag sheet with five buckets",
                    "Check line at a difference of zero",
                    "Inventory list beside the result",
                    "Cover note with no filing advice",
                    "End wallet copied to next start",
                ],
            ),
            kind="mini_recap",
        ),
        sec(
            "recap",
            "recap_checklist",
            "Recap Checklist",
            """
            Read this before you close the folder. Every row sits in one bucket, and inventory is a list rather than a result.
            Bybit and Pionex were exported for the same month, per bot, with row counts checked.
            A capped file was replaced by one read only pull, and that pull was the file you summed.
            The EXAMPLE check can land on zero, and a mistag can miss by more than the row.
            The package has raw files, tags, the check, inventory, and a cover note that does not tell anyone how to file.
            Say the five buckets before you say the difference. Result, trading fees, funding fees, transfers in, transfers out.
            Then say inventory, which is a list and not a bucket. If you say the difference first, you will be tempted to edit a column until it matches the wallet.
            """,
            checks(
                "Recap Checklist",
                [
                    "Five buckets, one row each",
                    "Inventory kept off the result",
                    "Bybit and Pionex both exported",
                    "Row counts checked for a cap",
                    "Wallet check at zero",
                    "Package without filing advice",
                ],
            ),
            items=[
                "Each row sits in only one bucket",
                "Inventory is listed and not treated as a result",
                "Bybit and Pionex are exported per bot",
                "A capped file is not the file you sum",
                "The wallet check difference is zero",
                "The raw export stays untouched",
                "The cover note does not tell anyone how to file",
            ],
        ),
        sec(
            "outro",
            "outro",
            "Lesson Close",
            """
            You can now separate a closed result from fees, funding, and transfers, and you can show the difference on the wallet.
            The next lesson is the capstone. You will take a full paper deployment across both exchanges and score it on a one hundred point rubric.
            Bring this month's check with you. A plan that cannot be recorded is not finished.
            The records row on the capstone rubric is this folder, with a name and a day of the month. A row that points at your memory fails that score.
            That is the close of this lesson.
            Educational content only, not financial advice.
            """,
            T("NEXT", "Lesson Close", "A plan that cannot be recorded is not a finished plan."),
        ),
    ],
}
