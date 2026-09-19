THE CASH-FLOW FORECASTER
A 13-week rolling cash forecast that runs in your browser.
From "Build It With AI" — Episode 3.

---------------------------------------------------------------
TWO-MINUTE SETUP
---------------------------------------------------------------
1. Double-click Cash_Flow_Forecaster.html. It opens in your browser.
   There is nothing to install, no account, and no internet needed.
2. Type your real bank balance into "Bank balance today".
3. Set "As of" to today.
4. Replace the sample rows with yours:
   - Money coming in: name, amount, the date, how often it repeats,
     and how confident you are it actually lands (an invoice you have
     sent is not the same as cash in the bank).
   - Money going out: same, minus the confidence.
   Use "edit" to change an amount, "x" to delete, "+ Add" for a new row.
5. Read the red strip at the top. That is your answer.

Your file saves itself in this browser. Click "Backup" to keep a copy
you can move to another machine, and "Restore" to load it.

---------------------------------------------------------------
HOW THE MATHS WORKS (so you can trust it)
---------------------------------------------------------------
Weeks run MONDAY to SUNDAY. Each week is labelled with the Friday
inside it, because Friday is the day the money questions get asked.
Week 1 is the Monday-to-Sunday week containing your "as of" date.

Closing balance carries forward. Week 1 opens at the balance you typed;
every week after that opens where the last one closed.

Money in counts at amount x confidence. A $24,600 invoice at 70%
confidence contributes $17,220. Money out counts in full, always —
you do not get to be optimistic about a bill.

Monthly and quarterly items keep their day of the month. If a month is
too short for that day (the 31st in a 30-day month), the payment lands
on the last day of that month instead of being skipped.

DANGER WEEK is the first week your closing balance goes below zero.
CUSHION WEEK is the first week it goes below the cushion you set.
You want to know about the cushion week; you need to know about the
danger week.

---------------------------------------------------------------
THE THREE WHAT-IF CONTROLS
---------------------------------------------------------------
CUSTOMERS PAY N DAYS LATE moves the date of every incoming payment
forward by N days and recalculates. This is the one that matters. If a
payment was due inside your 13 weeks and the delay pushes it past the
end, it is removed from the forecast and added to "Pushed out of
quarter" — so you can see exactly how much cash the delay costs you,
not just that the line went down.

SALES COME IN X% UNDER scales every incoming amount down by X%.

CUSHION sets the balance you want to stay above.

---------------------------------------------------------------
WHAT IT DOES NOT DO — THE HONEST CORNER
---------------------------------------------------------------
- It does not connect to your bank or your accounting software. You
  type the numbers in. That is deliberate: no connection means no
  subscription, no permissions, and nothing to break when a vendor
  changes an API. It also means the forecast is exactly as good as
  what you put in.
- It does not do multi-currency, consolidations across companies, or
  three-way forecasting (P&L, balance sheet and cash together). If you
  need those, the paid tools genuinely earn their money.
- It does not email you. Nothing here will wake you up at 6am to say
  week seven went red. You have to open it — so open it every Friday.
- It does not know that an invoice is disputed, or that your best
  customer is about to go quiet. Judgement is still your job.

Fathom, Float and the rest are real products with real teams behind
them. If you are running a finance function, buy one. If you are an
owner who just needs to know which Friday is the tight one, this file
does that, for nothing, forever.

---------------------------------------------------------------
HOW IT WAS TESTED
---------------------------------------------------------------
- A second, completely independent implementation of the forecast was
  written in Python using a different algorithm, and both were run
  across 44 combinations of delay, sales drop, cushion and start date.
  5,808 values were compared. They agree on every one.
- 150 checks then ran in a real browser with ALL network traffic
  blocked, including the exported CSV re-parsed and compared row by
  row against that independent reference.
- Zero console errors. Zero network requests. The file genuinely works
  with the internet turned off — try it.

The sample company, Halloway Mechanical, is fictional, and so is every
number in the sample data.
