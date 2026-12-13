# TB-11 The group summary, the quotation and the booking from a group

This book is for the tester who checks the page **Group Summary** (`groups-summary.html`) of the admin portal: the details and cards of a group, its financial summary, the quotation (`quote.html`) and the PDF quotation, and the booking that the button **Create Booking** makes from a group. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first.

The list of groups and the schedule of all groups are in TB-10. The pages of passengers, hotels, rooms, activities and transport have books of their own, TB-12 to TB-16. The refusals of roles and of the other tenant are in TB-18.

## What the page shows

1. A header card with the group's name and a pencil icon **Edit Group** (`#btnEditGroup`), its status badge, the partner, the arrival, the departure, and the passengers and nights (`6 pax, 4 nights`). Dates read like `26 DEC 2026 10:00`.
2. An action bar: **Passengers**, **Accommodation**, **Transportation**, **Activities**, **Calendar**, the menu **Quote** with **Itemized prices** (`#btnQuoteItemized`), **Description only** (`#btnQuoteSimple`) and **PDF Quotation** (`#btnQuotePdf`), the selector of the quote currency (`#quoteCurrencySelect`), **Print** (`#btnPrint`) and **Create Booking** (`#btnCreateBooking`). **Calendar** is not tested (TB-01, section 9).
3. The **Financial Summary**, with the columns Incl., Item, Qty, Cost, Price, Margin and Ccy, and a line **Total:**. Cost and Price are the amounts of one unit. Margin is the margin of the whole line. The unit of a room is one room for one night, so the quantity of a hotel line is its rooms times its nights (owner's decision of 2026-12-12). The totals are in the local currency of the tenant, AED.
4. Four cards on the right: **Group Info**, **Accommodation**, **Transportation** and **Activities**.
5. The section **Schedule**, with the events of the group by date, and its own **Print**.

The cases use the priced items of SP-10. Its financial summary has these lines:

| Item | Qty | Cost | Price | Margin | Ccy |
|---|---|---|---|---|---|
| `TQA Hotel Marina` | 12 | 300.00 | 375.00 | 900.00 | AED |
| `Airport pickup (14-Seater)` | 1 | 300.00 | 400.00 | 100.00 | AED |
| `TQA Desert Safari - Adults` | 4 | 150.00 | 200.00 | 200.00 | AED |
| `TQA Desert Safari - Children` | 2 | 75.00 | 100.00 | 50.00 | AED |
| **Total** | | **4650.00** | **5900.00** | **1250.00** | AED |

The tenant `TQA-ALPHA` has the local currency AED, and its quotation currencies include USD.

---

## TC-11-01 The summary shows the group's details, cards and schedule

**Verifies** REQ-GRP-005 and the summary page of `implementation.md`, section 5.4. The summary shows the essentials of a group at a glance and leads to each of its parts.

**Test objects.** TO-17, TO-10

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} at 10:00 and departing on {departure} at 18:00.
2. `GRP-AGENT` filled it with six passengers with SP-06, and gave it the priced items of SP-10, with the activity on {day_two}.
3. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-01 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Manage** on the card of {group_name}. | The page **Group Summary** opens. The breadcrumb reads `Groups` and {group_name}. |
| 2 | Look at the header card. | It shows {group_name}, a grey badge `IN PREPARATION`, `TQA Partner Alpha Tours`, {arrival} at 10:00 and {departure} at 18:00 in the form `26 DEC 2026 10:00`, and `6 pax, 4 nights`. |
| 3 | Look at the card **Group Info**. | It shows the arrival and the departure as in the header, `6 Adults, 0 Children` and `IN PREPARATION`. |
| 4 | Look at the card **Accommodation**. | It shows `TQA Hotel Marina` and `3 rooms x 4 nights`. |
| 5 | Look at the card **Transportation**. | It shows {arrival} at 10:30 and `Airport pickup (14-Seater)`. |
| 6 | Look at the card **Activities**. | It shows {day_two} in the form `27.12` with `TQA Desert Safari`, then `6 pax`, a grey ticket icon and a grey truck icon. |
| 7 | Look at the section **Schedule**. | Under the date row of {arrival} are `Airport pickup` at 10:30 and `Check-in: TQA Hotel Marina` at 14:00. Under {day_two} is `TQA Desert Safari` at 15:00. Under {departure} is `Check-out: TQA Hotel Marina` at 11:00. |
| 8 | Press **Passengers**, then **Back to Summary**. Do the same with **Accommodation**, **Transportation** and **Activities**. | Each button opens the page of that part for {group_name}: **Group Passengers**, **Group Accommodation**, **Group Transportation** and **Group Activities**. Each **Back to Summary** returns to the summary of {group_name}. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderGroupHeader`, `renderGroupInfoCard`, `renderAccommodationCard`, `renderTransportCard`, `renderActivitiesCard` and `renderSummarySchedule` in `tqweb-adm/js/modules/groups-summary.js`. The endpoint `groups/group/loadExpanded`.

---

## TC-11-02 The financial summary lists each priced item with its margin, and the totals

**Verifies** REQ-FIN-001 and REQ-FIN-002. The summary adds up the costs and prices of rooms, transport and activities, shows the margin of each line and of the group, and groups the rooms by hotel and rate.

**Test objects.** TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-02 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the lines of the **Financial Summary**. | There are four lines, each ticked in **Incl.**, as in the table at the top of this book. The three rooms of `TQA Hotel Marina` share one line with the quantity 12: three rooms for four nights. The adults and the children of `TQA Desert Safari` have a line each. |
| 2 | Check the margin of each line. | Each margin is (Price minus Cost) times Qty: `900.00`, `100.00`, `200.00` and `50.00`. |
| 3 | Look at the line **Total:**. | It shows `4650.00`, `5900.00`, `1250.00` and `AED`. No second line **Total (…)** shows, because the group is in AED. |
| 4 | Look for a sub-total of each kind: accommodation, transport and activities. | The summary shows a sub-total for each kind: accommodation `3600.00`, `4500.00`, `900.00`; transport `300.00`, `400.00`, `100.00`; activities `750.00`, `1000.00`, `250.00`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `createFinancialSummary`, `renderFinancialItems` and `updateTotals` in `tqweb-adm/js/modules/groups-summary.js`.

---

## TC-11-03 The financial summary follows a change of price, and splits rooms of different rates

**Verifies** REQ-FIN-001 and REQ-FIN-002. The totals change when a part of the group changes, and rooms of one hotel with different prices show on separate lines.

**Test objects.** TO-17, TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-03 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Accommodation**, and open the **Rooming List** of `TQA Hotel Marina`. Press the icon **Edit** of room 3, set its **Price** to `400`, and press **Save Room**. Go back to the summary with **Back to Accommodation** and **Back to Summary**. | The summary shows two lines of `TQA Hotel Marina`: one with Qty `8`, Cost `300.00`, Price `375.00` and Margin `600.00`, and one with Qty `4`, Cost `300.00`, Price `400.00` and Margin `400.00`. |
| 2 | Look at the line **Total:**. | It shows `4650.00`, `6000.00` and `1350.00`. |
| 3 | Press **Transportation**. Open `Airport pickup`, set its **Price** to `450`, and press **Save**. Go back to the summary. | The line `Airport pickup (14-Seater)` shows Price `450.00` and Margin `150.00`. The total shows `4650.00`, `6050.00` and `1400.00`. |
| 4 | Press **Activities**. Open `TQA Desert Safari`, set **Children** to `3`, and press **Save Activity**. Go back to the summary. | The line `TQA Desert Safari - Children` shows Qty `3` and Margin `75.00`. The total shows `4725.00`, `6150.00` and `1425.00`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `createFinancialSummary` in `tqweb-adm/js/modules/groups-summary.js`: rooms share a line when they have the same hotel, cost and price.

---

## TC-11-04 Excluding an item removes it from the totals

**Verifies** REQ-FIN-004. Each line has a tick box. An excluded line is not counted in the totals, and the summary shows the included and the excluded totals.

**Test objects.** TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-04 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Clear the tick in **Incl.** of the line `Airport pickup (14-Seater)`. | The line stays on the page. The total changes at once to `4350.00`, `5500.00` and `1150.00`. |
| 2 | Clear the tick of the line `TQA Desert Safari - Children` as well. | The total changes to `4200.00`, `5300.00` and `1100.00`. |
| 3 | Tick both lines again. | The total is back to `4650.00`, `5900.00` and `1250.00`. |
| 4 | Clear the tick of `Airport pickup (14-Seater)` again, and look for the total of the excluded lines. | The summary shows the included total, `4350.00`, `5500.00` and `1150.00`, and an excluded total of `300.00`, `400.00` and `100.00`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `onIncludeChange` and `updateTotals` in `tqweb-adm/js/modules/groups-summary.js`. The choice is held in the page only and is lost on reload.

---

## TC-11-05 An extra cost of an activity shows as a line of cost only

**Verifies** REQ-FIN-001 and the extra costs of an activity (`inbound-operations.md`, use case 4). An extra cost, such as a guide fee, adds to the cost of the group and lowers its margin.

**Test objects.** TO-17, TO-15

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-05 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Activities**. On the row of `TQA Desert Safari`, press the icon **Details**. In the extra costs, fill in **Description** `Guide fee`, **Cost** `250` and the currency AED, and press **Add**. Close the dialog and go back to the summary. | A fifth line shows: `TQA Desert Safari - Guide fee`, Qty `1`, Cost `250.00`, Price `0.00`, Margin `-250.00`, `AED`. |
| 2 | Look at the line **Total:**. | It shows `4900.00`, `5900.00` and `1000.00`. |
| 3 | Clear the tick of the line `TQA Desert Safari - Guide fee`. | The total is back to `4650.00`, `5900.00` and `1250.00`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `createFinancialSummary` in `tqweb-adm/js/modules/groups-summary.js`, the part on extra costs. The endpoint `groups/extracost/write`.

---

## TC-11-06 An amount in another currency is converted into the totals in AED

**Verifies** REQ-FIN-005 as TQPro implements it: each line keeps its own currency, and the totals convert every line into the local currency with the rates stored on the group. Where the group's currency is not AED, a second total line shows the totals in the group's currency. REQ-FIN-005 asked for no conversion in its first phase; the conversion was added later.

**Test objects.** TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The group has stored exchange rates: on **Incoming Groups**, the dialog **Edit Group** of {group_name} shows the line `1 AED = … USD` under its fields. If it shows `Rates will be fetched on save`, the browser could not reach the rates service when the group was saved, and the case is blocked.
3. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-06 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `usd_rate` | produced | Step 1. The number of US dollars for 1 AED, from the line `1 AED = … USD` of the dialog **Edit Group**, such as `0.2723`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | On **Incoming Groups**, press **Edit** on the card of {group_name}, read the line `1 AED = … USD`, and close the dialog with **Cancel**. Open the summary of the group again with **Manage**. | The line shows a rate with four decimals. Write it down as {usd_rate}. |
| 2 | Press **Transportation**. Add a transport with **Description** `Desert transfer`, **Start Time** {day_two} at 14:00, **Vehicle Type** **Sedan car**, **Cost** `100`, **Price** `150` and **Currency** USD, and press **Save**. Go back to the summary. | A line `Desert transfer (Sedan car)` shows Qty `1`, Cost `100.00`, Price `150.00`, Margin `50.00` and `USD`. |
| 3 | Look at the line **Total:**. | The cost is 4650 plus 100 divided by {usd_rate}. The price is 5900 plus 150 divided by {usd_rate}. The margin is the price minus the cost. The currency is `AED`. Accept a difference of 0.05 AED, because the rate on the dialog is rounded. |
| 4 | Press the pencil icon **Edit Group**, set **Currency** to USD, and press **Save**. | The notice `Group updated successfully` shows. Under **Total:**, a line **Total (USD):** shows each total of step 3 times {usd_rate}, with `USD`. |
| 5 | Set **Currency** back to AED with the pencil icon, and press **Save**. | The line **Total (USD):** is gone. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `convertToLocal` and `convertFromLocal` in `tqweb-adm/js/modules/exchange-rate-service.js`. `updateTotals` in `tqweb-adm/js/modules/groups-summary.js`. `updateRateDisplay` in `tqweb-adm/js/modules/groups-list.js`.

---

## TC-11-07 The group is edited from its summary

**Verifies** REQ-GRP-003 and REQ-GRP-004. A group's details and status can be changed from its summary, and the summary shows the change at once.

**Test objects.** TO-10

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-07 <date of the run>`. |
| `new_name` | new | `QA TC-11-07 <date of the run> edited`. |
| `arrival` | new | The date 14 days after the run. |
| `new_departure` | new | The date 19 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the pencil icon **Edit Group** (`#btnEditGroup`) next to the name. | The dialog **Edit Group** opens with the values of the group. **Partner Agency** shows `TQA Partner Alpha Tours` and cannot be changed. |
| 2 | Set **Group Name** to {new_name}, **Departure Date/Time** to {new_departure} at 18:00, **Nights** to `5`, **Group Leader** to `Test Leader Two` and **Status** to **Quote Sent**. Press **Save** (`#btnSaveGroup`). | The dialog closes and the notice `Group updated successfully` shows. The header and the breadcrumb show {new_name}, the header a light blue badge `QUOTE SENT`, the new departure and `6 pax, 5 nights`. |
| 3 | Reload the page. | The header and the breadcrumb show {new_name}, `QUOTE SENT`, the new departure and `6 pax, 5 nights`. |
| 4 | Open **Incoming Groups** and press **Edit** on the card of {new_name}. | The dialog shows every value of step 2. |

**Postconditions.**

1. The status of {new_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openEditGroupModal` and `saveGroup` in `tqweb-adm/js/modules/groups-summary.js`. The endpoint `groups/group/write`.

---

## TC-11-08 The edit dialog of the summary refuses a missing name and a departure before the arrival, negative

**Verifies** REQ-VAL-001 and REQ-VAL-003. A group keeps a name, an arrival and a departure, and its departure comes after its arrival, also when it is edited from the summary.

**Test objects.** TO-10

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-08 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `early_departure` | new | The date 12 days after the run, two days before the arrival. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the pencil icon **Edit Group**. Clear **Group Name** and press **Save**. | The notice `Group name, arrival and departure dates are required` shows. The dialog stays open. |
| 2 | Type {group_name} back into **Group Name**. Set **Departure Date/Time** to {early_departure} at 18:00 and press **Save**. | An error notice shows `Failed to save group: Departure date must be after the arrival date`. The dialog stays open. |
| 3 | Close the dialog with **Cancel** and reload the page. | The header shows {group_name} with its old departure. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveGroup` in `tqweb-adm/js/modules/groups-summary.js`, which checks only that the fields are filled. `doWriteGroup` in `GroupApi`, which refuses the order of the dates.

---

## TC-11-09 A reload of the summary shows a change that another agent made

**Verifies** REQ-GRP-003 and the decision of 2026-12-07 that any agent edits any group. When two agents work on one group, each sees the other's saved changes after a reload.

**Test objects.** TO-10

**Priority.** Normal

**Uses.** GRP-AGENT, GRP-AGENT-2, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. `GRP-AGENT` is signed in in one private window, and `GRP-AGENT-2` in another, each with SP-02.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-09 <date of the run>`. |
| `new_name` | new | `QA TC-11-09 <date of the run> renamed`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open **Incoming Groups** and press **Manage** on the card of {group_name}. | The summary of {group_name} opens. |
| 2 | As `GRP-AGENT-2`, open **Incoming Groups**, press **Edit** on the card of {group_name}, set **Group Name** to {new_name} and **Status** to **Quote Sent**, and press **Save Group**. | The notice `Group updated successfully` shows. The card shows {new_name}. |
| 3 | As `GRP-AGENT`, within five minutes of step 1, reload the summary. | The header shows {new_name} and the badge `QUOTE SENT`. |
| 4 | As `GRP-AGENT`, wait until five minutes have passed since step 1, and reload the summary again. | The header shows {new_name} and `QUOTE SENT`. |

**Postconditions.**

1. The status of {new_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `loadGroupData` in `tqweb-adm/js/modules/groups-summary.js` reads the group from `GroupUtils.getCachedGroup` in `groups-core.js`, a copy in the browser's session storage that **Manage** writes and that is kept for five minutes.

---

## TC-11-10 The itemised quotation lists the included items with their prices and the total

**Verifies** REQ-QTE-001. The quotation for the partner shows the group's details, each included item with its price, and the total, ready to print.

**Test objects.** TO-17

**Priority.** Critical

**Uses.** GRP-AGENT, TQA-ALPHA, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}. The selector of the quote currency shows **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-10 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Quote**, then **Itemized prices**. | A new tab opens the page **Quotation** (`quote.html`), with the heading `Quotation`. |
| 2 | Look at the table. | Its columns are `Item`, `Qty`, `Unit Price` and `Amount`. It has the four lines of the financial summary, in the same order. |
| 3 | Check each line. | `TQA Hotel Marina`, `12`, `AED 375.00`, `AED 4,500.00`. `Airport pickup (14-Seater)`, `1`, `AED 400.00`, `AED 400.00`. `TQA Desert Safari - Adults`, `4`, `AED 200.00`, `AED 800.00`. `TQA Desert Safari - Children`, `2`, `AED 100.00`, `AED 200.00`. No cost and no margin shows. |
| 4 | Look at **Total amount**. | It reads `AED 5,900.00`, the same as the total price of the summary. |
| 5 | Look for the group's details. | The quotation shows the group name {group_name}, the dates {arrival} to {departure} and the number of passengers, 6. |
| 6 | Look at the company in the header. | The header names the company of the tenant, {TQA-ALPHA.name}, with its address and contacts. It names no other company. |
| 7 | Print the page with the browser's print (**Ctrl+P**) and choose to save it as PDF. | The preview shows every line and the total. Attach the PDF. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `printQuote` in `tqweb-adm/js/modules/groups-summary.js` passes the included lines through the browser's session storage. `tqweb-adm/quote.html` draws them. Its company header is written into the page.

---

## TC-11-11 The quotation with descriptions only shows no prices but the total

**Verifies** REQ-QTE-001, the choice between an itemised and a summary-only quotation.

**Test objects.** TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}, with the quote currency **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-11 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Quote**, then **Description only**. | A new tab opens the page **Quotation**. Its columns are `Item` and `Quantity`. |
| 2 | Look at the lines. | The four lines show their names and quantities: 3, 1, 4 and 2. No unit price and no amount shows on any line. |
| 3 | Look at **Total amount**. | It reads `AED 5,900.00`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `printQuote(false)` in `tqweb-adm/js/modules/groups-summary.js`, and the header `header-simple` of `tqweb-adm/quote.html`.

---

## TC-11-12 A quotation in US dollars converts every price

**Verifies** REQ-QTE-001 with the quote currency of the summary. A quotation in another currency shows every price and the total converted with the group's rate.

**Test objects.** TO-17

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The browser of `GRP-AGENT` can reach the rates service: the address `https://open.er-api.com/v6/latest/AED` opens and shows `"result":"success"`. If it does not, the case is blocked.
3. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-12 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `usd_rate` | produced | Step 2. The number of US dollars for 1 AED, from the dialog **Edit Group**, after the quotation refreshed the rates. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Choose **USD - US Dollar** in the selector of the quote currency. Press **Quote**, then **Itemized prices**. | A new tab opens the page **Quotation** with the heading `Quotation (USD)`. |
| 2 | In the summary's tab, open **Incoming Groups**, press **Edit** on the card of {group_name}, read the line `1 AED = … USD`, and close the dialog with **Cancel**. | The line shows a rate with four decimals. Write it down as {usd_rate}. |
| 3 | In the quotation's tab, check each line. | Each unit price is the AED price of the summary times {usd_rate}, written as `USD` and the amount, such as `USD 102.11` for 375 AED at 0.2723. Each amount is the quantity times the unit price. Accept a difference of 0.01 USD for each unit. |
| 4 | Look at **Total amount**. | It is 5900 times {usd_rate}, written as `USD` and the amount, within 0.05 USD. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `printQuote` in `tqweb-adm/js/modules/groups-summary.js` refreshes the rates with `fetchRates` and saves them on the group. `convertAmount` in `tqweb-adm/js/modules/exchange-rate-service.js`.

---

## TC-11-13 Excluded items stay out of the quotation and of its PDF

**Verifies** REQ-FIN-004 and REQ-QTE-001. The quotation includes only the lines marked as included.

**Test objects.** TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}, with the quote currency **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-13 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Clear the tick in **Incl.** of the line `Airport pickup (14-Seater)`. | The total price shows `5500.00`. |
| 2 | Press **Quote**, then **Itemized prices**. | The quotation has three lines, without `Airport pickup (14-Seater)`. **Total amount** reads `AED 5,500.00`. |
| 3 | Go back to the summary's tab. Press **Quote**, then **PDF Quotation**. | The notice `PDF quotation generated` shows, and the PDF opens in a new tab. |
| 4 | Look at the cost table and the total of the PDF. | The table has three lines, without `Airport pickup (14-Seater)`. The total reads `AED 5,500.00`. |
| 5 | Look at the section **Transport** and at the section **Schedule** of the PDF. | Neither names `Airport pickup`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `printQuote` and `generatePdfQuotation` in `tqweb-adm/js/modules/groups-summary.js`. `extractIncludedIds`, `buildTransportSection` and `buildScheduleSection` in `GroupQuotationPdfRenderer` of `tqapp`.

---

## TC-11-14 A quotation with no included item is refused, negative

**Verifies** REQ-QTE-001. A quotation needs at least one included item.

**Test objects.** TO-17, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, and gave it no hotel, transport or activity.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-14 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the **Financial Summary**. | It reads `No items to display`, and the total shows `0.00`, `0.00` and `0.00`. |
| 2 | Press **Quote**, then **Itemized prices**. | The notice `No items to quote` shows. No new tab opens. |
| 3 | Press **Quote**, then **Description only**. | The notice `No items to quote` shows. No new tab opens. |
| 4 | Press **Quote**, then **PDF Quotation**. | The notice `No items to quote` shows. No PDF opens. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `printQuote` and `generatePdfQuotation` in `tqweb-adm/js/modules/groups-summary.js`.

---

## TC-11-15 The PDF quotation holds the group, its services, the prices and the schedule

**Verifies** REQ-QTE-001 and the PDF quotation of `implementation.md`, section 4.10.

**Test objects.** TO-17

**Priority.** Critical

**Uses.** GRP-AGENT, TQA-ALPHA, SP-02, SP-05, SP-06, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, filled it with six passengers with SP-06, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}, with the quote currency **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-15 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Quote**, then **PDF Quotation** (`#btnQuotePdf`). | The notice `PDF quotation generated` shows, and the PDF opens in a new tab. Save it and attach it. |
| 2 | Look at the group's details. | The PDF shows the title `Quotation`, {group_name}, `TQA Partner Alpha Tours`, the dates {arrival} and {departure}, `4` nights and `6` passengers. |
| 3 | Look at the section **Accommodation**. | One row: `TQA Hotel Marina`, check-in {arrival}, check-out {departure}, status `CONFIRMED`. |
| 4 | Look at the sections **Activities** and **Transport**. | Activities: `TQA Desert Safari` on {day_two} at 15:00, `4` adults and `2` children. Transport: `Airport pickup` on {arrival} at 10:30, `14-Seater`. |
| 5 | Look at the cost table. | Its columns are `Item`, `Qty`, `Unit Price` and `Amount`. Its lines and amounts are those of step 3 of TC-11-10, such as `TQA Hotel Marina`, `12`, `AED 375.00`, `AED 4,500.00`. |
| 6 | Look at the total. | It reads `AED 5,900.00`. |
| 7 | Look at the section **Schedule**. | It lists the activity and the transport by date and time. |
| 8 | Look at the company in the header and in the footer. | Both name the company of the tenant, {TQA-ALPHA.name}. The footer shows the date of the run. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `generatePdfQuotation` in `tqweb-adm/js/modules/groups-summary.js`. `GroupManagerFacade.generateQuotationPdf` and `GroupQuotationPdfRenderer` in `tqapp`, with the template `config/templates/group/pdf-quotation-template.html`. The company comes from the settings `tqpro.company.*`. The endpoint `groups/quotation/generatePdf`.

---

## TC-11-16 The PDF quotation in US dollars converts every price

**Verifies** REQ-QTE-001 with the quote currency of the summary. A PDF in another currency shows every price and the total converted, as the page **Quotation** does.

**Test objects.** TO-17

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The group has stored exchange rates, as in precondition 2 of TC-11-06.
3. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-16 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `usd_rate` | produced | Step 1. The number of US dollars for 1 AED, from the dialog **Edit Group**. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | On **Incoming Groups**, press **Edit** on the card of {group_name}, read the line `1 AED = … USD`, and close the dialog with **Cancel**. Open the summary again with **Manage**. | Write the rate down as {usd_rate}. |
| 2 | Choose **USD - US Dollar** in the selector of the quote currency. Press **Quote**, then **PDF Quotation**. | The notice `PDF quotation generated` shows, and the PDF opens. Save it and attach it. |
| 3 | Look at the cost table. | Each unit price is the AED price times {usd_rate}, written as `USD` and the amount, such as `USD 102.11` for 375 AED at 0.2723, within 0.01 USD. |
| 4 | Look at the total. | It is 5900 times {usd_rate}, written as `USD` and the amount, within 0.05 USD. It is not `USD 5,900.00`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `generatePdfQuotation` in `tqweb-adm/js/modules/groups-summary.js` sends the lines with their prices in their own currency. `buildCostRows` and `buildTotalAmount` in `GroupQuotationPdfRenderer` write the prices with the code of the quote currency and convert nothing.

---

## TC-11-17 Opening a quotation keeps a change that another agent saved meanwhile

**Verifies** that no data of a group is lost (Critical in the priorities of `test-objects.md`). Opening a quotation must not write an older copy of the group over a change that another agent saved after the summary was opened.

**Test objects.** TO-10, TO-17

**Priority.** Critical

**Uses.** GRP-AGENT, GRP-AGENT-2, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. `GRP-AGENT` is signed in in one private window, and `GRP-AGENT-2` in another, each with SP-02.
3. The browser of `GRP-AGENT` can reach the rates service, as in precondition 2 of TC-11-12. If it cannot, the case is blocked.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-17 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open **Incoming Groups** and press **Manage** on the card of {group_name}. | The summary shows the badge `IN PREPARATION`. |
| 2 | As `GRP-AGENT-2`, open **Incoming Groups**, press **Edit** on the card of {group_name}, set **Status** to **Quote Sent** and **Group Leader** to `Test Leader Two`, and press **Save Group**. | The notice `Group updated successfully` shows. The card shows `QUOTE SENT`. |
| 3 | As `GRP-AGENT`, without reloading the summary, press **Quote**, then **Itemized prices**. | The quotation opens in a new tab. |
| 4 | As `GRP-AGENT-2`, reload **Incoming Groups** and press **Edit** on the card of {group_name}. | The badge reads `QUOTE SENT`, and the dialog shows **Status** **Quote Sent** and **Group Leader** `Test Leader Two`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `printQuote` in `tqweb-adm/js/modules/groups-summary.js` saves the whole group, as the page loaded it, with `GroupsAPI.saveGroup` whenever it gets rates.

---

## TC-11-18 The quotation shows text of the group as text, not as markup

**Verifies** the rule of the admin portal that text entered by a user is shown as text (CLAUDE.md: `escapeHtml()` before inserting user data). Text that looks like HTML must not change the quotation or run in the browser of the person who opens it.

**Test objects.** TO-17, TO-03

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}, with the quote currency **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-18 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `marked_text` | literal | `QA <b>bold</b> pickup` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Transportation**. Open `Airport pickup`, set its **Description** to {marked_text}, and press **Save**. Go back to the summary. | The financial summary shows the line `QA <b>bold</b> pickup (14-Seater)`, with the angle brackets as text. |
| 2 | Press **Quote**, then **Itemized prices**. | The quotation shows the line `QA <b>bold</b> pickup (14-Seater)` exactly so, with the angle brackets as text. No word of it is bold. |
| 3 | Go back to the summary's tab and press **Quote**, then **PDF Quotation**. | The PDF shows `QA <b>bold</b> pickup` as text in the section **Transport** and in the cost table. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `tqweb-adm/quote.html` builds each line from `item.desc` without `escapeHtml`. `GroupQuotationPdfRenderer.escapeXml` escapes the PDF.

---

## TC-11-19 Create Booking makes a booking with the group's services, amounts and passengers

**Verifies** BK-061 of `doc/features/booking/requirements.md`. A booking is made from an inbound group: the partner agency becomes the customer, each hotel becomes one line with its rooms added up, each transport and activity becomes a line, and every passenger is carried over.

**Test objects.** TO-18, TO-17

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, filled it with six passengers with SP-06, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-19 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of the summary. |
| `booking_ref` | produced | Step 4. The reference of the booking, from the notice or the heading of the booking page. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Read the address of the page. | It ends in `groupId=` and a number. Write the number down as {group_id}. The button **Create Booking** (`#btnCreateBooking`) shows. |
| 2 | Press **Create Booking**. | The dialog **Create / Update Booking** opens. It says that the booking is made or updated from the group, and that the partner agency becomes the customer. It has the buttons **Cancel** and **Continue**. |
| 3 | Press **Cancel**. | The dialog closes. No notice shows, and the page stays on the summary. |
| 4 | Press **Create Booking**, then **Continue**. | The notice `Booking saved:` with a reference shows. Write the reference down as {booking_ref}. The page **Booking Detail** of {booking_ref} opens. |
| 5 | Look at the tab **Overview**. | **Booking Ref** {booking_ref}, **Status** `Enquiry`, **Travel Dates** from {arrival} to {departure}, **Currency** `AED`, **Total Cost** `AED 4,650.00`, **Total Sell** `AED 5,900.00`, **Balance Due** `AED 5,900.00`. |
| 6 | Open the tab **Services**. | Three lines: `TQA Hotel Marina (3 rooms)` with Cost `AED 3,600.00` and Sell `AED 4,500.00`, for three rooms over four nights; `Airport pickup` with Qty 1, Cost `AED 300.00` and Sell `AED 400.00`; `TQA Desert Safari` with Qty 6, Cost `AED 750.00` and Sell `AED 1,000.00`. The totals read Total Cost `AED 4,650.00`, Total Sell `AED 5,900.00` and Margin `AED 1,250.00`. |
| 7 | Open the tab **Passengers**. | Six passengers with the names of the group's passengers. The first is marked as the lead. |
| 8 | Press **Back** to open **Bookings**, and find the row of {booking_ref}. | Under the reference reads `Inbound Group #` and {group_id}. **Customer** shows `TQA Partner Alpha Tours`. **Status** shows `Enquiry`. **Agent** shows the user name of `GRP-AGENT`, not an identifier of the system. |

**Postconditions.**

1. The booking {booking_ref} is cancelled with **Cancel Booking** on its page, with the reason **Client Request**.
2. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `createBookingFromGroup` in `tqweb-adm/js/modules/groups-summary.js`. `GroupManagerFacade.createBookingFromInboundGroup` and `buildServiceLinesFromGroupHotels`, `buildServiceLinesFromGroupTransports` and `buildServiceLinesFromGroupServices` in `tqapp`. `renderServiceLines` in `tqweb-adm/js/modules/booking-detail.js` multiplies each line by its quantity. The endpoint `groups/group/createBooking`. Use SP-08 for the log of the call `createBookingFromGroup` when a step fails.

---

## TC-11-20 Create Booking again updates the same booking with the group's changes

**Verifies** BK-061: a booking in the status Enquiry or Quoted is updated in place from its group, with its lines and passengers replaced.

**Test objects.** TO-18

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, filled it with six passengers with SP-06, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-20 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `booking_ref` | produced | Step 1. The reference of the booking made in step 1. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Create Booking**, then **Continue**. | The notice `Booking saved:` with a reference shows, and the page **Booking Detail** opens. Write the reference down as {booking_ref}. |
| 2 | Open the summary of {group_name} again. Press **Transportation** and add a transport with **Description** `Hotel transfer`, **Start Time** {departure} at 08:00, **Vehicle Type** **14-Seater**, **Cost** `100`, **Price** `150` and **Currency** AED. Press **Save**. | The transport is saved. |
| 3 | Press **Passengers**. Edit the second passenger, set the last name to `Resynced`, and save. Go back to the summary. | The financial summary shows the total `4750.00`, `6050.00` and `1300.00`. |
| 4 | Press **Create Booking**, then **Continue**. | The notice `Booking saved: ` followed by {booking_ref} shows: the same reference as in step 1. The page **Booking Detail** of {booking_ref} opens. |
| 5 | Look at the tab **Overview**. | **Total Cost** `AED 4,750.00` and **Total Sell** `AED 6,050.00`. |
| 6 | Open the tab **Services**. | Four lines: the three of TC-11-19, step 6, and `Hotel transfer` with Qty 1, Cost `AED 100.00` and Sell `AED 150.00`. No line appears twice. |
| 7 | Open the tab **Passengers**. | Six passengers. The second has the last name `Resynced`. |
| 8 | Press **Back** to open **Bookings**. Look at the rows marked `Inbound Group #` with the number of this group, the number after `groupId=` in the address of its summary. | There is one such row, {booking_ref}. |

**Postconditions.**

1. The booking {booking_ref} is cancelled with **Cancel Booking** on its page, with the reason **Client Request**.
2. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `GroupManagerFacade.createBookingFromInboundGroup`, `findExistingGroupBooking` and `updateExistingBooking` in `tqapp`.

---

## TC-11-21 A confirmed booking is not overwritten from its group, negative

**Verifies** BK-061: a booking that is confirmed or beyond is not changed from its group. The agent must cancel it or amend it by hand.

**Test objects.** TO-18

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-21 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `booking_ref` | produced | Step 1. The reference of the booking made in step 1. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Create Booking**, then **Continue**. | The page **Booking Detail** opens. Write the reference down as {booking_ref}. |
| 2 | Press **Change Status**. Choose **Confirmed** in **New Status**, type `QA test` in **Reason / Notes**, and press **Change**. | The status badge reads `Confirmed`. |
| 3 | Open the summary of {group_name} again. Press **Transportation**, open `Airport pickup`, set its **Price** to `900`, and press **Save**. Go back to the summary. | The total price shows `6400.00`. |
| 4 | Press **Create Booking**, then **Continue**. | An error notice shows `Failed: A booking already exists for this group (ref: ` followed by {booking_ref} and `, status: CONFIRMED). Cancel it first or amend manually.`. The page stays on the summary. |
| 5 | Open the booking {booking_ref} from **Bookings**. | **Status** `Confirmed`, **Total Sell** `AED 5,900.00`. The tab **Services** still shows `Airport pickup` with Sell `AED 400.00`. |

**Postconditions.**

1. The booking {booking_ref} is cancelled with **Cancel Booking** on its page, with the reason **Client Request**.
2. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `BOOKING_UPDATABLE_STATUSES` and `createBookingFromInboundGroup` in `GroupManagerFacade`.

---

## TC-11-22 After its booking is cancelled, a group can make a new booking

**Verifies** BK-061 and the refusal message of TC-11-21, which tells the agent to cancel the booking first. Once the booking is cancelled, **Create Booking** makes a new one.

**Test objects.** TO-18

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-22 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `booking_ref` | produced | Step 1. The reference of the first booking. |
| `second_ref` | produced | Step 4. The reference of the second booking. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Create Booking**, then **Continue**. | The page **Booking Detail** opens. Write the reference down as {booking_ref}. |
| 2 | Press **Cancel Booking**, choose the reason **Client Request**, and confirm. | The status badge reads `Cancelled`. |
| 3 | Open the summary of {group_name} again. | The summary opens. |
| 4 | Press **Create Booking**, then **Continue**. | The notice `Booking saved:` with a new reference shows, not {booking_ref}. Write it down as {second_ref}. The page **Booking Detail** of {second_ref} opens with **Status** `Enquiry` and **Total Sell** `AED 5,900.00`. |

**Postconditions.**

1. The booking {second_ref}, if made, is cancelled with **Cancel Booking** on its page, with the reason **Client Request**.
2. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `findExistingGroupBooking` in `GroupManagerFacade` returns the first booking of the group whatever its status, so a cancelled booking blocks a new one.

---

## TC-11-23 The summary and its schedule open the print preview

**Verifies** REQ-QTE-001, "formatted for printing", for the summary page.

**Test objects.** TO-17, TO-03

**Priority.** Low

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-23 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Print** (`#btnPrint`) in the action bar. | The browser's print preview opens. It shows the header card, the financial summary with its total, the four cards and the schedule. The breadcrumb does not show. |
| 2 | Close the preview. Press **Print** in the header of the section **Schedule**. | The same print preview opens. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `setupEventListeners` in `tqweb-adm/js/modules/groups-summary.js`: both buttons call `window.print()`.

---

## TC-11-24 A room's rate counts for each night of its hotel booking

**Verifies** REQ-FIN-001 and REQ-FIN-002 with the owner's decision of 2026-12-12: the cost and price of a room are for one room and one night. The summary, the quotation and the booking count each room for each night of its hotel booking.

**Test objects.** TO-17, TO-13, TO-14

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}, with the quote currency **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-24 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `late_checkout` | new | The date 19 days after the run, one day after {departure}. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the line `TQA Hotel Marina` of the **Financial Summary**. | Qty `12`, Cost `300.00`, Price `375.00`, Margin `900.00`. The total shows `4650.00`, `5900.00` and `1250.00`. |
| 2 | Press **Accommodation**. Open the booking of `TQA Hotel Marina`, set **Check-out** to {late_checkout} at 11:00, and press **Save**. Go back to the summary. | The card **Accommodation** shows `3 rooms x 5 nights`. The line `TQA Hotel Marina` shows Qty `15`, Cost `300.00`, Price `375.00` and Margin `1125.00`. |
| 3 | Look at the line **Total:**. | It shows `5550.00`, `7025.00` and `1475.00`. |
| 4 | Press **Quote**, then **Itemized prices**. | The line reads `TQA Hotel Marina`, `15`, `AED 375.00`, `AED 5,625.00`. **Total amount** reads `AED 7,025.00`. |
| 5 | Go back to the summary's tab. Press **Quote**, then **PDF Quotation**. | The PDF's cost table has the same line, and its total reads `AED 7,025.00`. Attach the PDF. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `createFinancialSummary` in `tqweb-adm/js/modules/groups-summary.js` counts each room once, whatever the nights. `buildServiceLinesFromGroupHotels` in `GroupManagerFacade` adds up the room costs once as well. The outbound groups multiply by the nights (`doc/features/booking/requirements.md`, section 8.1).

---

## TC-11-25 The cost and price of a line can be changed on the summary

**Verifies** REQ-FIN-003. The user can change the cost and the price of any line of the financial summary, and the margins and totals follow at once.

**Test objects.** TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}, with the quote currency **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-25 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | On the line `Airport pickup (14-Seater)`, change the **Price** to `450`. | The line's margin shows `150.00` at once. The total shows `4650.00`, `5950.00` and `1300.00`. |
| 2 | On the same line, change the **Cost** to `320`. | The margin shows `130.00`. The total shows `4670.00`, `5950.00` and `1280.00`. |
| 3 | Press **Quote**, then **Itemized prices**. | The line reads `Airport pickup (14-Seater)`, `1`, `AED 450.00`, `AED 450.00`. **Total amount** reads `AED 5,950.00`. |
| 4 | Go back to the summary's tab and reload it. | The line still shows Cost `320.00` and Price `450.00`, and the total `4670.00`, `5950.00` and `1280.00`. |
| 5 | Press **Transportation** and open `Airport pickup`. | **Cost** shows `320` and **Price** `450`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderFinancialItems` in `tqweb-adm/js/modules/groups-summary.js` draws Cost and Price as text. Today they are changed only on the pages of each part, as in TC-11-03.

---

## TC-11-26 Each quotation is kept as a numbered version of the group

**Verifies** REQ-QTE-002. Each generated quotation gets a version number and keeps its data as it was when it was made. The user can open the earlier versions from the group.

**Test objects.** TO-17

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}, with the quote currency **AED**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-26 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Quote**, then **Itemized prices**. | The quotation opens and shows version 1. |
| 2 | Go back to the summary's tab. Press **Transportation**, open `Airport pickup`, set its **Price** to `450`, and press **Save**. Go back to the summary. | The total price shows `5950.00`. |
| 3 | Press **Quote**, then **Itemized prices**. | The quotation opens and shows version 2, with `Airport pickup (14-Seater)` at `AED 450.00` and the total `AED 5,950.00`. |
| 4 | Go back to the summary's tab and look for the quotations of the group. | The group lists two quotations, version 1 and version 2, each with the date and time it was made, the user who made it and its total: `AED 5,900.00` and `AED 5,950.00`. |
| 5 | Open version 1 from that list. | It shows `Airport pickup (14-Seater)` at `AED 400.00` and the total `AED 5,900.00`, as it was made in step 1. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `printQuote` in `tqweb-adm/js/modules/groups-summary.js` keeps the lines in the browser's session storage only. The group has a field `quoteId` (`implementation.md`, section 3.2) that no page fills.

---

## TC-11-27 The extra costs of an activity are carried into the booking

**Verifies** BK-061 with the owner's decision of 2026-12-12: the booking made from a group carries the extra costs of its activities, so that the booking's cost matches the summary's.

**Test objects.** TO-18, TO-15

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-11-27 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `booking_ref` | produced | Step 2. The reference of the booking. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add the extra cost `Guide fee` of 250 AED to `TQA Desert Safari`, as in step 1 of TC-11-05, and go back to the summary. | The total shows `4900.00`, `5900.00` and `1000.00`. |
| 2 | Press **Create Booking**, then **Continue**. | The page **Booking Detail** opens. Write the reference down as {booking_ref}. |
| 3 | Look at the tab **Overview**. | **Total Cost** `AED 4,900.00` and **Total Sell** `AED 5,900.00`. |
| 4 | Open the tab **Services**. | Besides the three lines of TC-11-19, step 6, a line `TQA Desert Safari - Guide fee` shows Cost `AED 250.00` and Sell `AED 0.00`. The margin of the booking reads `AED 1,000.00`. |

**Postconditions.**

1. The booking {booking_ref} is cancelled with **Cancel Booking** on its page, with the reason **Client Request**.
2. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `buildServiceLinesFromGroupServices` in `GroupManagerFacade` makes one line per activity from its adult and child amounts, and leaves out `extraCosts`.
