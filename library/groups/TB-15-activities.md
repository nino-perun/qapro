# TB-15 The activities of a group

This book is for the tester who checks the page **Group Activities** (`groups-activities.html`) of the admin portal: adding, editing and deleting activities, the product lookup, the totals of an activity, its extra costs, its ticket requirements, and the offline tickets that fulfil them. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first.

The transport that **Transfer Included** creates is in TB-10 (TC-10-12) and TB-16. The amounts of activities in the financial summary, and the extra costs carried into a booking, are in TB-11. The refusals of roles and of the other tenant, including assigning another tenant's tickets, are in TB-18.

## What the page shows

1. The heading **Activities Management** with the button **Add Activity** (`#btnAddActivity`), and a line with the group's name, its status badge and the number of activities.
2. A card for each activity, sorted by date and time. Its header has the activity's name and the icons **Details**, **Edit** (pencil) and **Delete** (bin). Its body has the date and time in the form `27 DEC 2026 15:00`, the line `4 adults, 2 children`, a ticket icon (grey: no tickets; red: tickets needed; green: tickets purchased), a truck icon (green when a transfer is included), the meeting point, the line `Cost: 750.00 | Price: 1000.00` with `(incl. … extra)` when there are extra costs, and pills such as `Tickets needed`, `Tickets OK`, `Transfer incl.` or `OK`.
3. With no activity, the page shows `No Activities` and a second **Add Activity**.
4. The dialog **New Activity** or **Edit Activity** has the fields Activity/Product *, Date/Time *, Duration (hours), Adults, Children, Currency, Adult Cost (per person), Adult Price (per person), Child Cost (per person), Child Price (per person), Has Tickets, Tickets Purchased, Transfer Included, Meeting Point and Notes, and the buttons **Delete** (when editing), **Cancel** and **Save Activity** (`#btnSaveActivity`). A new activity starts with **Adults** set to the group's number of passengers, **Children** `0` and the group's currency.
5. The dialog of **Details** carries the activity's name as its title. It has the section **Extra Costs** (Description, Cost, Ccy, and **Add**) and, when **Has Tickets** is ticked, the section **Ticket Requirements** (Attraction, Needed, Fulfilled, Status, and **Add**), and the button **Close**. Closing it reloads the cards.

The offline tickets come from the attraction `TQA Aquarium` of SP-04, step 5. No page of the admin portal assigns them to a group (TC-15-12), so the cases that need assigned tickets use SP-12.

---

## TC-15-01 An activity is added from the catalogue and keeps every field

**Verifies** REQ-ACT-001: an activity is made from a product of the catalogue with its date and time, adults and children, cost and price per adult and per child, the flags of tickets and transfers, and notes, and every field is saved.

**Test objects.** TO-15, TO-04

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, for 6 passengers in AED, arriving on {arrival}. It has no activity yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-01 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Activities**. | The page **Group Activities** opens with `No Activities`. |
| 2 | Press **Add Activity**. | The dialog **New Activity** opens with **Adults** `6`, **Children** `0` and **Currency** AED. |
| 3 | Type `TQA Des` in **Activity/Product**. | After the third letter, the list offers `TQA Desert Safari`. |
| 4 | Pick `TQA Desert Safari`. | The field's border turns green. |
| 5 | Fill in **Date/Time** {day_two} at 15:00, **Duration (hours)** `6`, **Adults** `4`, **Children** `2`, **Adult Cost (per person)** `150`, **Adult Price (per person)** `200`, **Child Cost (per person)** `75`, **Child Price (per person)** `100`, tick **Has Tickets**, leave **Tickets Purchased** and **Transfer Included** off, and fill in **Meeting Point** `Hotel lobby` and **Notes** `Bring water`. Press **Save Activity**. | The notice `Activity added successfully` shows. A card `TQA Desert Safari` shows {day_two} at 15:00, `4 adults, 2 children`, a red ticket icon, a grey truck, `Hotel lobby`, `Cost: 750.00` and `Price: 1000.00`, and the pill `Tickets needed`. |
| 6 | Reload the page. | The card is unchanged, including `Hotel lobby`. |
| 7 | Press the pencil **Edit** of the card. | The dialog **Edit Activity** shows every value of step 5, including **Duration (hours)** `6`, **Meeting Point** `Hotel lobby` and **Notes** `Bring water`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAddActivityModal` and `saveActivity` in `tqweb-adm/js/modules/groups-activities.js`. The endpoint `groups/tripservice/write`. The mapping `TripService` in `config/entities/group-entities.xml` has no field for the duration or the meeting point.

---

## TC-15-02 An activity without a product of the catalogue or a date is refused, negative

**Verifies** REQ-VAL-003 and REQ-ACT-001: the product and the date and time are required, and the product comes from the catalogue.

**Test objects.** TO-15, TO-04

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no activity yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-02 <date of the run>`. |
| `day_two` | new | The date 15 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Activity**, leave **Activity/Product** and **Date/Time** empty, and press **Save Activity**. | The notice `Activity name and date/time are required` shows. The dialog stays open. |
| 2 | Type `TQA Camel Race` in **Activity/Product** without picking from the list, fill in **Date/Time** {day_two} at 15:00, and press **Save Activity**. | The field turns amber, and the notice `Please select an activity from the lookup list` shows. |
| 3 | Clear the field, type `TQA Des`, pick `TQA Desert Safari`, clear **Date/Time**, and press **Save Activity**. | The notice `Activity name and date/time are required` shows. |
| 4 | Press **Cancel**. | The page still shows `No Activities`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveActivity` and `onProductInputCheck` in `tqweb-adm/js/modules/groups-activities.js`.

---

## TC-15-03 The activity dialog offers the variant and the guide of the requirement

**Verifies** REQ-ACT-001: the user selects the product's variant and enters the name of the guide or driver.

**Test objects.** TO-15, TO-04

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-03 <date of the run>`. |
| `day_two` | new | The date 15 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Activity** and pick `TQA Desert Safari`. | A field for the variant offers `Standard` and `Premium`, the variants of SP-04. |
| 2 | Choose `Premium`, fill in **Date/Time** {day_two} at 15:00, fill in the guide or driver `Omar Testguide`, and press **Save Activity**. | The notice `Activity added successfully` shows. The card names the variant `Premium`. |
| 3 | Reload the page and open the activity with the pencil **Edit**. | The dialog shows the variant `Premium` and the guide `Omar Testguide`. |
| 4 | Press **Add Activity** and pick `TQA City Tour`. | The variant field offers its one variant, already chosen. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `groups-activities.html` has no field for the variant or the guide. `CTripService` stores `guideName`; `GroupsAPI.productLookup` reads `product/productLookup`, which returns products, not variants.

---

## TC-15-04 The totals of an activity follow its counts and rates

**Verifies** REQ-ACT-001 and REQ-ACT-002: the system calculates the total cost and price from the quantities, and again when they change. The change is confirmed and saved.

**Test objects.** TO-15, TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-04 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the card `TQA Desert Safari`. | It reads `4 adults, 2 children`, `Cost: 750.00` and `Price: 1000.00`. |
| 2 | Open it with the pencil **Edit**, set **Adults** to `5` and **Adult Price (per person)** to `210`, and press **Save Activity**. | The notice `Activity updated successfully` shows. The card reads `5 adults, 2 children`, `Cost: 900.00` and `Price: 1250.00`. |
| 3 | Reload the page. | The card still reads `Cost: 900.00` and `Price: 1250.00`. |
| 4 | Press **Back to Summary** and look at the line **Total:** of the **Financial Summary**. | `4800.00`, `6150.00` and `1350.00`: the totals of SP-10 with the new amounts of the activity. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderActivityCards` in `tqweb-adm/js/modules/groups-activities.js`. `createFinancialSummary` in `groups-summary.js`.

---

## TC-15-05 An activity outside the group's stay is saved with a warning

**Verifies** REQ-VAL-001: activity dates should be within the group's trip dates, as a warning only.

**Test objects.** TO-15

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-05 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `late_day` | new | The date 20 days after the run, two days after {departure}. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Activity**, pick `TQA City Tour`, fill in **Date/Time** {late_day} at 10:00, and press **Save Activity**. | A warning says that the activity is after the group's departure, and lets the user save anyway. |
| 2 | Save anyway. | The notice `Activity added successfully` shows. The card shows {late_day}. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveActivity` in `tqweb-adm/js/modules/groups-activities.js` compares no date with the group's dates.

---

## TC-15-06 The activities are listed by date, each with its counts, prices and flags

**Verifies** REQ-ACT-004: the activities are shown as cards in date order, each with its name, date and time, participants, pricing, the flags of tickets and transfers, and the actions Edit and Delete.

**Test objects.** TO-15

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-06 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add `TQA City Tour` on {arrival} at 18:00 with **Adults** `6`, **Adult Cost (per person)** `50`, **Adult Price (per person)** `80`, and tick **Transfer Included**. Press **Save Activity**. | Two cards. `TQA City Tour` comes first, then `TQA Desert Safari`. The header reads `2 activities`. |
| 2 | Look at the card `TQA City Tour`. | {arrival} at 18:00, `6 adults, 0 children`, a grey ticket icon, a green truck, `Cost: 300.00`, `Price: 480.00` and the pill `Transfer incl.`. The icons **Details**, **Edit** and **Delete**. |
| 3 | Look at the card `TQA Desert Safari`. | {day_two} at 15:00, `4 adults, 2 children`, a grey ticket icon, a grey truck, `Cost: 750.00`, `Price: 1000.00` and the pill `OK`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `loadGroupData` and `renderActivityCards` in `tqweb-adm/js/modules/groups-activities.js`. `buildActivityAlerts` in `groups-core.js`.

---

## TC-15-07 An activity is deleted after a confirmation, with what belongs to it

**Verifies** REQ-ACT-003: the user deletes an activity after confirming, and it leaves the schedule and the financial summary. Its extra costs and the transfer that it created go with it.

**Test objects.** TO-15, TO-17, TO-03

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-07 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `TQA Desert Safari` with the pencil **Edit**, tick **Transfer Included**, and press **Save Activity**. Press **Back to Summary**. | The schedule has a row `Transfer: TQA Desert Safari`. |
| 2 | Go back to **Activities**. Press the bin **Delete** of `TQA Desert Safari`. | The dialog **Delete Activity** asks `Are you sure you want to delete activity "TQA Desert Safari"?`, with **Cancel** and **Delete**. |
| 3 | Press **Cancel**. | The card is still there. |
| 4 | Press the bin again, then **Delete**. | The notice `Activity deleted successfully` shows. The page shows `No Activities`. |
| 5 | Press **Back to Summary**. | The schedule has neither `TQA Desert Safari` nor `Transfer: TQA Desert Safari`. The **Financial Summary** has no line of the activity, and **Total:** reads `3900.00`, `4900.00` and `1000.00`. |
| 6 | Press **Transport**. | Only `Airport pickup` is listed. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `confirmDelete`, `deleteActivity` and `doDeleteActivity` in `tqweb-adm/js/modules/groups-activities.js`. `NTSGroupService.deleteTripService` deletes the extra costs, the ticket requirements and the linked transport before the activity.

---

## TC-15-08 Extra costs are added to an activity and counted in its cost

**Verifies** the extra costs of an activity (TO-15; `implementation.md`, section 5.8): fixed costs that do not depend on the number of passengers, added to the activity's cost.

**Test objects.** TO-15

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-08 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the icon **Details** of `TQA Desert Safari`. | A dialog titled `TQA Desert Safari` opens. **Extra Costs** reads `No extra costs`. **Ticket Requirements** is not shown, because **Has Tickets** is off. |
| 2 | Leave the description empty, fill in the cost `120`, and press **Add**. | The notice `Description is required` shows. |
| 3 | Fill in the description `Guide fee`, the cost `120` and **Ccy** AED, and press **Add**. Then add `Parking`, `30`, AED. | The notice `Extra cost added` shows each time. The table lists `Guide fee`, `120.00`, `AED` and `Parking`, `30.00`, `AED`. |
| 4 | Press **Close**. | The card reads `Cost: 900.00`, `Price: 1000.00` and `(incl. 150.00 extra)`. |
| 5 | Open **Details** again and press the bin of `Parking`. | The notice `Extra cost deleted` shows. Only `Guide fee` remains. |
| 6 | Press **Close** and reload the page. | The card reads `Cost: 870.00` and `(incl. 120.00 extra)`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openActivityDetails`, `addExtraCost` and `deleteExtraCost` in `tqweb-adm/js/modules/groups-activities.js`. The endpoints `groups/extracost/write`, `list` and `delete`. `GroupManagerFacade` sums the extra costs into `extraCostTotal`.

---

## TC-15-09 An extra cost in another currency is converted before it is counted

**Verifies** REQ-FIN-001 for the extra costs of an activity: an amount in another currency is converted into the activity's currency before it is added.

**Test objects.** TO-15, TO-17

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, in AED, and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-09 <date of the run>`. |
| `usd_rate` | produced | Step 1. The number of US dollars for 1 AED, from the line `1 AED = … USD` of the dialog **Edit Group**, such as `0.2723`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Edit** on the card of {group_name}, read the line `1 AED = … USD`, and press **Cancel**. Open the group with **Manage**, then **Activities**. | Write the rate down as {usd_rate}. |
| 2 | Press **Details** of `TQA Desert Safari`, add `Park permit`, `100`, **Ccy** USD, and press **Close**. | The card's extra reads 100 divided by {usd_rate}, in AED, not `100.00`. Its cost is 750 plus that amount. Accept a difference of 0.05 AED. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `GroupManagerFacade` adds `ec.getCost()` of each extra cost whatever its currency, and `renderActivityCards` adds `extraCostTotal` to the cost.

---

## TC-15-10 Ticket requirements are added to an activity that has tickets

**Verifies** REQ-ACT-001 and the ticket requirements of an activity (TO-15): an activity with tickets lists the attractions and the number of tickets it needs, and shows that they are still needed.

**Test objects.** TO-15

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10. The attraction `TQA Aquarium` exists (SP-04, step 5).
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-10 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `TQA Desert Safari` with the pencil **Edit**, tick **Has Tickets**, and press **Save Activity**. | The card has a red ticket icon and the pill `Tickets needed`. |
| 2 | Press **Details**. | The section **Ticket Requirements** shows, reading `No ticket requirements`. |
| 3 | Leave the attraction empty and press its **Add**. | The notice `Select an attraction` shows. |
| 4 | Type `TQA Nowhere` as the attraction and press **Add**. | The notice `Please select a valid attraction from the list` shows. |
| 5 | Pick `TQA Aquarium`, set the quantity to `6`, and press **Add**. | The notice `Ticket requirement added` shows. The row reads `TQA Aquarium`, Needed `6`, Fulfilled `0`, and a red badge `Needed`. |
| 6 | Press **Close** and reload the page. | The card still has the pill `Tickets needed`. **Details** still lists the requirement. |
| 7 | In **Details**, press the bin of the requirement. | The notice `Ticket requirement deleted` shows, and the table reads `No ticket requirements`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `toggleTicketReqsVisibility`, `addTicketReq` and `deleteTicketReq` in `tqweb-adm/js/modules/groups-activities.js`. The attractions come from `offline/attraction/list`.

---

## TC-15-11 Assigned offline tickets fulfil the requirement and mark the tickets purchased

**Verifies** REQ-ACT-001: pre-purchased offline tickets assigned to the activity count as fulfilled, and the flag **Tickets Purchased** is set automatically. By the owner's decision of 2026-12-12, it is set only when every ticket requirement of the activity is fulfilled, so that every page tells the same story.

**Test objects.** TO-15

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05, SP-10, SP-12

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10. `TQA Desert Safari` has **Has Tickets** ticked and a requirement of 6 `TQA Aquarium` tickets, made as in TC-15-10, steps 1 to 5.
2. At least 6 tickets of `TQA Aquarium` are available (SP-04, step 5).
3. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-11 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of **Group Activities**. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Read the address of the page. | Write down the number after `groupId=` as {group_id}. |
| 2 | Run SP-12 for {group_id} and `TQA Desert Safari`, with 4 tickets. Reload the page. | The answer of SP-12 lists 4 tickets. |
| 3 | Press **Details**. | The requirement reads Needed `6`, Fulfilled `4`, and the red badge `Needed`. Press **Close**. |
| 4 | Look at the card, and open it with the pencil **Edit**. | The card has a red ticket icon and the pill `Tickets needed`. **Tickets Purchased** is not ticked. Press **Cancel**. |
| 5 | Press **Back to Summary**, look at the icon of tickets on the card **Activities**, then go back to **Activities**. | The icon is red. |
| 6 | Run SP-12 again with 2 tickets. Reload the page and press **Details**. | The requirement reads Fulfilled `6` and a green badge `Fulfilled`. |
| 7 | Press **Close**, and open the activity with the pencil **Edit**. | The card has a green ticket icon and the pill `Tickets OK`. **Tickets Purchased** is ticked. Press **Cancel**. |
| 8 | Press **Back to Summary**. | The icon of tickets on the card **Activities** is green. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card. The 6 tickets stay sold to it.

**Source evidence.** `OfflineTicketFacade.assignTicketsToGroup` and `NTSGroupService.countFulfilledTickets`, which counts the tickets of the activity and attraction that are sold or reserved. `renderTicketReqsTable` and `buildActivityAlerts` in the admin portal. `assignTicketsToGroup` sets **Tickets Purchased** on every assignment, however many tickets; the card's ticket icon (`renderActivityCards`), the summary's icon (`groups-summary.js`) and the schedule export (`ScheduleExcelService`) read that flag.

---

## TC-15-12 Offline tickets are assigned to a group activity from the Offline Tickets pages

**Verifies** REQ-ACT-001: pre-purchased offline tickets can be assigned to the activity from the Offline Tickets module.

**Test objects.** TO-15

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10. `TQA Desert Safari` has **Has Tickets** ticked and a requirement of 2 `TQA Aquarium` tickets.
2. At least 2 tickets of `TQA Aquarium` are available (SP-04, step 5).
3. The tester is signed in as `GRP-AGENT`.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-12 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open the pages of **Offline Tickets** from the menu, starting with the inventory and the sale page. | One of them offers to assign available tickets to a group activity. |
| 2 | Choose 2 available tickets of `TQA Aquarium`, and assign them to the activity `TQA Desert Safari` of {group_name}, picked by the group's name. | The page confirms the assignment. The tickets show as sold to the group. |
| 3 | Open **Group Activities** of {group_name} and press **Details** of `TQA Desert Safari`. | The requirement reads Fulfilled `2` and the badge `Fulfilled`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `OfflineAPI.assignGroup` in `tqweb-adm/js/modules/offline-tickets-common.js` calls `offline/sale/assign-group`, but no page calls it.

---

## TC-15-13 Deleting an activity returns its offline tickets to stock

**Verifies** REQ-ACT-003 for an activity that holds sold offline tickets, with the owner's decision of 2026-12-12: the activity is deleted after a confirmation that names the tickets, and its tickets return to stock.

**Test objects.** TO-15, TO-03

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05, SP-10, SP-12

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10. `TQA Desert Safari` has **Has Tickets** ticked, a requirement of 1 `TQA Aquarium` ticket, and an extra cost `Guide fee` of 120 AED.
2. At least 1 ticket of `TQA Aquarium` is available (SP-04, step 5).
3. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-13 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of **Group Activities**. |
| `ticket_id` | produced | Step 1. The `ticketId` of the one ticket that SP-12 lists in its answer. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Read the address of the page, and run SP-12 for {group_id} and `TQA Desert Safari` with 1 ticket. Keep the console open. Reload the page. | Write down {group_id}, and the `ticketId` of the answer as {ticket_id}. |
| 2 | Press the bin **Delete** of `TQA Desert Safari`. | The dialog **Delete Activity** names the activity and says that its 1 offline ticket returns to stock. |
| 3 | Press **Delete**. | The notice `Activity deleted successfully` shows. The page shows `No Activities`. |
| 4 | In the console of step 1, run `const { tlinq } = await import('./js/modules/globals.js');` and then `await tlinq('offline/ticket/read', { session: '', ticketId: {ticket_id} })`. | The ticket has the status `AVAILABLE` and no `tripServiceId`. |
| 5 | Reload the page and press **Back to Summary**. | The schedule and the **Financial Summary** have no `TQA Desert Safari`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card. The ticket is back in the stock of SP-04, step 5.

**Source evidence.** `offlineticket.trip_service_id` references `tripservice` with no `ON DELETE` rule (`config/db-changes/0028-offline-tickets-group-payment.sql`), so `NTSGroupService.deleteTripService` fails and rolls back, and the page shows `Failed to delete activity: Cannot delete trip service` with the number. Nothing releases the tickets.

---

## TC-15-14 Closing the activity dialog with unsaved changes warns first

**Verifies** REQ-UX-001: the page warns before changes are lost, with the choices Save and Continue, Discard and Continue, and Cancel.

**Test objects.** TO-15, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-14 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `TQA Desert Safari`, set **Adults** to `3`, and press **Cancel**. | A warning asks what to do with the unsaved change, offering Save and Continue, Discard and Continue, and Cancel. |
| 2 | Choose Discard and Continue. | The card still reads `4 adults, 2 children`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** No groups page tracks unsaved changes (see TC-10-16).

---

## TC-15-15 Text that looks like markup shows as text on the activities page

**Verifies** the rule of the admin portal that text entered by a user is shown as text (CLAUDE.md: `escapeHtml()` before inserting user data). It guards the cards and the tables of **Details**.

**Test objects.** TO-15, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-15 <date of the run>`. |
| `marked_text` | literal | `<b>Bold</b>` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `TQA Desert Safari`, set **Meeting Point** to {marked_text}, and press **Save Activity**. | The card shows `<b>Bold</b>` with the angle brackets as text. Nothing is bold. |
| 2 | Press **Details** and add an extra cost with the description {marked_text} and the cost `1`. | The row shows `<b>Bold</b>` with the angle brackets as text. |
| 3 | Press **Close** and **Back to Summary**. | Nothing on the summary is bold or broken. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderActivityCards` and `renderExtraCostsTable` in `tqweb-adm/js/modules/groups-activities.js` escape the meeting point and the description. The meeting point is not stored (TC-15-01), so step 1 holds only until a reload.

---

## TC-15-16 Unticking Transfer Included asks before deleting the transfer

**Verifies** the owner's decision of 2026-12-12 on the transfer of an activity: when **Transfer Included** is unticked, the page asks whether to delete the transfer that the activity created, and deletes it only if the user agrees.

**Test objects.** TO-15, TO-16, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Activities** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-15-16 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `TQA Desert Safari`, tick **Transfer Included**, and press **Save Activity**. Press **Back to Summary**, then **Transport**. | Two transports: `Airport pickup` and `Transfer: TQA Desert Safari`. |
| 2 | Go back to **Activities**, open `TQA Desert Safari`, untick **Transfer Included**, and press **Save Activity**. | A dialog asks whether to delete the transport `Transfer: TQA Desert Safari` too, with a choice to keep it. |
| 3 | Choose to keep it. | The notice `Activity updated successfully` shows. The card has a grey truck. On **Transport**, `Transfer: TQA Desert Safari` is still listed. |
| 4 | Back on **Activities**, tick **Transfer Included** again and save. | On **Transport**, `Transfer: TQA Desert Safari` is listed once, not twice. |
| 5 | Untick **Transfer Included**, press **Save Activity**, and agree to delete the transfer. | The notice `Activity updated successfully` shows. On **Transport**, only `Airport pickup` is listed. The schedule of the summary has no `Transfer: TQA Desert Safari`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `GroupManagerFacade.autoCreateTransferForActivity` creates the transfer, or returns the one already linked to the activity, and never deletes it. `saveActivity` in `tqweb-adm/js/modules/groups-activities.js` asks nothing.

