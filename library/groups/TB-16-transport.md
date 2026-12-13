# TB-16 The transport of a group

This book is for the tester who checks the page **Group Transportation** (`groups-transport.html`) of the admin portal: adding, editing and deleting the ground transport of a group, the supplier lookup, and what a transport means for the schedule and the summary. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first.

The transfer that an activity creates with **Transfer Included** is made in TB-15 (TC-15-16) and shown on the schedule in TB-10 (TC-10-12). The amounts of transport in the financial summary are in TB-11. The refusals of roles and of the other tenant, including the other tenant's suppliers in the lookup, are in TB-18.

## What the page shows

1. The heading **Transportation Management** with the button **Add Transport** (`#btnAddTransport`), and a line with the group's name, its status badge and the number of transports.
2. A table with the columns Date/Time, Description, Supplier, From, To, Vehicle, Driver, Driver Phone, Ccy, Cost, Price and Actions, sorted by date and time. Actions holds a pencil (**Edit**) and a bin (**Delete**). A click on a row opens the transport too.
3. With no transport, the page shows `No Transportation` and a second **Add Transport**.
4. The dialog **New Transport** or **Edit Transport** has the fields Supplier (Transport Company), Description *, Start Time *, Duration (hours), From, To, Vehicle Type, Driver, Driver Phone, Confirmed, Cost, Price, Currency and Notes, and the buttons **Delete** (when editing), **Cancel** and **Save** (`#btnSaveTransport`). A new transport starts with the group's currency.
5. The vehicle types are Sedan car, 7-Seater (SUV), 14-Seater, 24-Seater, 30-Seater, 40-Seater and 52-Seater.

On the schedule of the summary and of **Incoming Groups**, a transport carries the pills `Not booked` (no supplier), `Unconfirmed` or `Confirmed`, `No driver` and `No phone`.

---

## TC-16-01 A transport is added with a supplier of the CRM and keeps every field

**Verifies** REQ-TXP-001: a transport is scheduled with its description, transport company, date and time, vehicle type, duration, driver, telephone, cost, price and notes, for the right group.

**Test objects.** TO-16, TO-04

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, in AED, arriving on {arrival}. It has no transport yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-01 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Transport**. | The page **Group Transportation** opens with `No Transportation`. |
| 2 | Press **Add Transport**. | The dialog **New Transport** opens with empty fields and **Currency** AED. |
| 3 | Type `TQA Tra` in **Supplier (Transport Company)** and pick `TQA Transport LLC`. | The field's border turns green. |
| 4 | Fill in **Description** `Airport pickup`, **Start Time** {arrival} at 10:30, **Duration (hours)** `1`, **From** `DXB Terminal 3`, **To** `TQA Hotel Marina`, **Vehicle Type** **14-Seater**, **Driver** `Sam Testdriver`, **Driver Phone** `+971500000016`, tick **Confirmed**, and fill in **Cost** `300`, **Price** `400` and **Notes** `Meet at arrivals`. Press **Save**. | The notice `Transport added successfully` shows. The table has one row: {arrival} at 10:30, `Airport pickup`, `TQA Transport LLC`, `DXB Terminal 3`, `TQA Hotel Marina`, `14-Seater`, `Sam Testdriver`, `+971500000016`, `AED`, `300.00` and `400.00`. |
| 5 | Reload the page. | The row is unchanged, including the supplier `TQA Transport LLC`. |
| 6 | Click the row (not an icon). | The dialog **Edit Transport** shows every value of steps 3 and 4, including **Duration (hours)** `1`, **Confirmed** ticked and **Notes** `Meet at arrivals`. The supplier's border is green. |
| 7 | Press **Cancel** and **Back to Summary**, and look at the schedule. | The row `Airport pickup` at 10:30 has the pill `Confirmed`, and none of `Not booked`, `No driver` or `No phone`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAddTransportModal` and `saveTransport` in `tqweb-adm/js/modules/groups-transport.js`. The endpoint `groups/transport/write`. The mapping `TripTransport` in `config/entities/group-entities.xml` reads the supplier's name from the CRM by `partnerid`.

---

## TC-16-02 The supplier comes from the transport suppliers of the CRM

**Verifies** REQ-TXP-001 and TO-04: the transport company is selected from the CRM's suppliers. A company that is not a supplier is not offered, and a name typed without picking is not kept silently.

**Test objects.** TO-16, TO-04

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}. It has no transport yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-02 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Transport** and type `TQA Par` in **Supplier (Transport Company)**. | No company is offered: `TQA Partner Alpha Tours` and `TQA Partner Beta Travel` are partner agencies, not suppliers. The field turns amber. |
| 2 | Clear the field and type `TQA Bus Company`, a name that is not in the CRM. Fill in **Description** `City transfer` and **Start Time** {arrival} at 18:00, and press **Save**. | The page refuses, as the hotel and activity pages do, with a notice to pick a supplier from the list. No transport is added. |
| 3 | Clear the supplier, leaving it empty, and press **Save**. | The notice `Transport added successfully` shows. A transport without a supplier is allowed. The row's Supplier reads `-`. |
| 4 | Press **Back to Summary** and look at the schedule. | The row `City transfer` has the pill `Not booked`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `onPartnerSearch` and `onPartnerInputCheck` in `tqweb-adm/js/modules/groups-transport.js`; the lookup is `customer/supplierLookup`. `saveTransport` accepts an unmatched name without a word, and the mapping stores only `partnerid`, so the name is gone after a reload.

---

## TC-16-03 A transport without a description or a start time is refused, negative

**Verifies** REQ-VAL-003 and REQ-TXP-001: the description and the date and time are required.

**Test objects.** TO-16

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}. It has no transport yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-03 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Transport**, fill in **Start Time** {arrival} at 10:30 only, and press **Save**. | The notice `Description and start time are required` shows. The dialog stays open. |
| 2 | Type three spaces into **Description** and press **Save**. | The same notice shows. |
| 3 | Fill in **Description** `Airport pickup`, clear **Start Time**, and press **Save**. | The same notice shows. |
| 4 | Press **Cancel**. | The page still shows `No Transportation`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveTransport` in `tqweb-adm/js/modules/groups-transport.js`.

---

## TC-16-04 A transport is edited, and the summary follows

**Verifies** REQ-TXP-002: every field of a transport can be edited, the change is confirmed and saved, and the financial summary follows.

**Test objects.** TO-16, TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-04 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the pencil **Edit** of `Airport pickup`. | The dialog **Edit Transport** opens with **14-Seater**, `300` and `400`, and the button **Delete**. |
| 2 | Set **Vehicle Type** to **24-Seater**, **Price** to `450`, **Driver** `Sam Testdriver`, **Driver Phone** `+971500000016`, tick **Confirmed**, and press **Save**. | The notice `Transport updated successfully` shows. The row reads `24-Seater`, `Sam Testdriver`, `+971500000016`, `300.00` and `450.00`. |
| 3 | Reload the page and open the transport. | The dialog shows the values of step 2, with **Confirmed** ticked. |
| 4 | Press **Cancel** and **Back to Summary**. | **Total:** of the **Financial Summary** reads `4650.00`, `5950.00` and `1300.00`. The schedule's row `Airport pickup` has the pill `Confirmed`, and neither `No driver` nor `No phone`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openEditTransportModal` and `saveTransport` in `tqweb-adm/js/modules/groups-transport.js`. `buildTransportAlerts` in `groups-core.js`.

---

## TC-16-05 The transports are listed by date and time, and the one being edited is highlighted

**Verifies** REQ-TXP-004: the transports are listed in a table with the description, date and time and vehicle type, the user can open one, and the selected one is highlighted.

**Test objects.** TO-16

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, departing on {departure}, and gave it the priced items of SP-10, with the pickup on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-05 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add `Airport drop-off` on {departure} at 14:00 with **Vehicle Type** **Sedan car**. Then add `Hotel to safari` on {arrival} at 08:00 with **7-Seater (SUV)**. | Three rows in this order: `Hotel to safari` on {arrival} at 08:00, `Airport pickup` on {arrival} at 10:30, `Airport drop-off` on {departure} at 14:00. The header reads `3 transports`. |
| 2 | Press the pencil **Edit** of `Airport pickup`, and look at the table behind the dialog. | The row of `Airport pickup` is highlighted as the transport being edited. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `loadGroupData` and `renderTransportTable` in `tqweb-adm/js/modules/groups-transport.js`. The edit happens in a dialog, and no row is marked.

---

## TC-16-06 A transport is deleted after a confirmation, and leaves the schedule and the summary

**Verifies** REQ-TXP-003: the user deletes a transport after confirming, and it is removed from the schedule and the financial summary.

**Test objects.** TO-16, TO-17, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-06 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the bin **Delete** of `Airport pickup`. | The dialog **Delete Transport** asks `Are you sure you want to delete transport "Airport pickup"?`, with **Cancel** and **Delete**. |
| 2 | Press **Cancel**. | The row is still there. |
| 3 | Press the bin again, then **Delete**. | The notice `Transport deleted successfully` shows. The page shows `No Transportation`. |
| 4 | Reload the page. | It still shows `No Transportation`. |
| 5 | Press **Back to Summary**. | The schedule has no `Airport pickup`. **Total:** of the **Financial Summary** reads `4350.00`, `5500.00` and `1150.00`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `confirmDelete`, `deleteTransport` and `doDeleteTransport` in `tqweb-adm/js/modules/groups-transport.js` call `groups/transport/delete`, which `GroupApi` does not have and `config/api-roles.properties` does not list.

---

## TC-16-07 The transfer of an activity is completed on the transport page

**Verifies** REQ-TXP-002 for a transfer that an activity created: it is listed with the other transports, every field can be filled in, and the schedule's warnings go away.

**Test objects.** TO-16, TO-15

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-04, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10, with the activity on {day_two}. `TQA Desert Safari` has **Transfer Included** ticked, so the group has the transport `Transfer: TQA Desert Safari`.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-07 <date of the run>`. |
| `day_two` | new | The date 15 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the table. | Two rows: `Airport pickup`, and `Transfer: TQA Desert Safari` on {day_two} at 15:00 with Supplier `-`. |
| 2 | Open `Transfer: TQA Desert Safari`. Pick the supplier `TQA Transport LLC`, set **Vehicle Type** **14-Seater**, **Driver** `Sam Testdriver`, **Driver Phone** `+971500000016`, tick **Confirmed**, set **Cost** `200` and **Price** `260`, and press **Save**. | The notice `Transport updated successfully` shows. The row shows the new values. |
| 3 | Press **Back to Summary** and look at the schedule. | The row `Transfer: TQA Desert Safari` has the pill `Confirmed` and none of `Not booked`, `No driver` or `No phone`. **Total:** reads `4850.00`, `6160.00` and `1310.00`. |
| 4 | Press **Activities**. | The card `TQA Desert Safari` still has the green truck and the pill `Transfer incl.`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `GroupManagerFacade.autoCreateTransferForActivity` creates the transfer with the activity's time and no supplier. `buildTransportAlerts` in `groups-core.js`.

---

## TC-16-08 Closing the transport dialog with unsaved changes warns first

**Verifies** REQ-UX-001: the page warns before changes are lost, with the choices Save and Continue, Discard and Continue, and Cancel.

**Test objects.** TO-16, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it the priced items of SP-10.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-08 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `Airport pickup`, set **Driver** to `Changed`, and press **Cancel**. | A warning asks what to do with the unsaved change, offering Save and Continue, Discard and Continue, and Cancel. |
| 2 | Choose Discard and Continue. | The row's Driver does not read `Changed`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** No groups page tracks unsaved changes (see TC-10-16).

---

## TC-16-09 Text that looks like markup shows as text on the transport page

**Verifies** the rule of the admin portal that text entered by a user is shown as text (CLAUDE.md: `escapeHtml()` before inserting user data). It guards the table, the confirmation of deletion and the schedule.

**Test objects.** TO-16, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Group Transportation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-16-09 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `marked_text` | literal | `<b>Bold</b>` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add a transport with **Description** {marked_text}, **Start Time** {arrival} at 10:30, **From** {marked_text} and **Driver** {marked_text}. | The row shows `<b>Bold</b>` three times with the angle brackets as text. Nothing is bold. |
| 2 | Press the bin **Delete** of the row. | The confirmation asks about `"<b>Bold</b>"` with the angle brackets as text. Press **Cancel**. |
| 3 | Press **Back to Summary**, and look at the schedule. | The transport reads `<b>Bold</b>` as text. Nothing is bold. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderTransportTable` in `tqweb-adm/js/modules/groups-transport.js` escapes each text. `TQ.confirm` escapes its message.
