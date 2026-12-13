# TB-13 The accommodation of a group

This book is for the tester who checks the page **Group Accommodation** (`groups-accommodation.html`) of the admin portal: adding, editing and deleting the hotel bookings of a group, the hotel lookup, the calculated nights, the booking status, and what a booking means for the summary. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first.

The rooms of a hotel booking and their passengers are in TB-14. The amounts of rooms in the financial summary are in TB-11. The refusals of roles and of the other tenant, including the hotels of another tenant in the lookup, are in TB-18.

## What the page shows

1. The heading **Accommodation Management** with the button **Add Hotel** (`#btnAddHotel`), and a line with the group's name, its status badge and the number of hotel bookings.
2. A table with the columns Hotel Name, Check-in, Check-out, Nights, Meal Plan, Rate Type, Confirmation #, Status and Actions, sorted by check-in. Actions holds a pencil (**Edit**), a door with the number of rooms (**Rooming List**) and a bin (**Delete**). A click on a row opens the booking too.
3. With no booking, the page shows `No Hotels Assigned` and a second **Add Hotel**.
4. The dialog **New Hotel** or **Edit Hotel** has the fields Hotel *, Check-in *, Check-out *, Nights (calculated, read-only), Meal Plan, Rate Type, Status, Confirmation Number, Currency and Notes, and the buttons **Delete** and **Rooming List** (when editing), **Cancel** and **Save** (`#btnSaveHotel`).
5. After a new booking is saved, the dialog **Set Up Rooms** asks `Hotel added. Would you like to set up rooms now?`, with **Cancel** and **Continue**.

The statuses of a booking follow REQ-ACC-001: Open, Requested, Quoted, Confirmed and Cancelled (owner's decision of 2026-12-12). Today's page offers Pending instead of Open, and no Quoted. Its badges are PENDING grey, REQUESTED amber, CONFIRMED green, CANCELLED red.

---

## TC-13-01 A hotel booking is added from the hotel master and keeps every field

**Verifies** REQ-ACC-001: a hotel booking is made with a hotel of the master data, its dates, the calculated nights, a status, a confirmation number, the currency and notes. Every field is saved.

**Test objects.** TO-13, TO-04

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} at 10:00 and departing on {departure} at 18:00. It has no hotel booking yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-01 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Accommodation**. | The page **Group Accommodation** opens with `No Hotels Assigned`. |
| 2 | Press **Add Hotel** (`#btnAddHotel`). | The dialog **New Hotel** opens. **Check-in** shows {arrival} at 10:00 and **Check-out** {departure} at 18:00, the group's dates. **Nights** shows `4`. **Currency** shows AED, the group's currency. |
| 3 | Type `TQA Hotel` in **Hotel**. | After the third letter, the list offers `TQA Hotel Marina` and `TQA Hotel Desert`. |
| 4 | Pick `TQA Hotel Marina`. | The field takes the name, and its border turns green. |
| 5 | Set **Check-in** to {arrival} at 14:00 and **Check-out** to {departure} at 11:00. Choose **Meal Plan** **Bed & Breakfast**, **Rate Type** **Net Rate** and **Status** **Requested**. Fill in **Confirmation Number** `TQA-CONF-13` and **Notes** `Sea view requested`. Press **Save**. | The dialog **Set Up Rooms** opens. |
| 6 | Press **Cancel**. | The notice `Hotel added successfully` shows. The table has one row: `TQA Hotel Marina`, {arrival} at 14:00 and {departure} at 11:00 in the form `26 DEC 2026 14:00`, `4`, `BB`, `NET`, `TQA-CONF-13` and an amber badge `REQUESTED`. The door shows `0` rooms. |
| 7 | Reload the page. | The row still shows `BB`, `NET` and `TQA-CONF-13`. |
| 8 | Press the pencil **Edit** of the row. | The dialog **Edit Hotel** shows every value of step 5, including **Meal Plan** **Bed & Breakfast**, **Rate Type** **Net Rate**, **Confirmation Number** `TQA-CONF-13` and **Notes** `Sea view requested`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAddHotelModal` and `saveHotel` in `tqweb-adm/js/modules/groups-accommodation.js`. The endpoint `groups/hotel/write`. `CTripHotel` and the mapping `TripHotel` in `config/entities/group-entities.xml`, which have no field for the meal plan, the rate type or the confirmation number.

---

## TC-13-02 After a new booking, the user can go straight to its rooms

**Verifies** the dialog **Set Up Rooms** of the accommodation page (`implementation.md`, section 5.7).

**Test objects.** TO-13, TO-14

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no hotel booking yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-02 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Hotel**, pick `TQA Hotel Desert`, keep the proposed dates, and press **Save**. | The dialog **Set Up Rooms** asks `Hotel added. Would you like to set up rooms now?`. |
| 2 | Press **Continue**. | The page **Rooming List** of `TQA Hotel Desert` opens, with no room. |
| 3 | Press **Back to Accommodation**. | The table lists `TQA Hotel Desert` once. |
| 4 | Open the booking with the pencil **Edit**, and press **Rooming List** in the dialog. | The page **Rooming List** of `TQA Hotel Desert` opens. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveHotel`, `goToRoomingList` and `navigateToRooming` in `tqweb-adm/js/modules/groups-accommodation.js`.

---

## TC-13-03 The nights follow the dates of the booking

**Verifies** REQ-ACC-001: the system calculates the number of nights.

**Test objects.** TO-13

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-03 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `day_six` | new | The date 19 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Hotel** and pick `TQA Hotel Marina`. Set **Check-in** to {arrival} at 14:00 and **Check-out** to {day_two} at 11:00. | **Nights** shows `1` as soon as the check-out is set. |
| 2 | Set **Check-out** to {day_six} at 11:00. | **Nights** shows `5`. |
| 3 | Try to type into **Nights**. | The field cannot be changed. |
| 4 | Press **Save**, then **Cancel** in **Set Up Rooms**. Reload the page. | The row shows `5` nights. |
| 5 | Press **Back to Summary** and look at the card **Accommodation**. | It shows `TQA Hotel Marina` and `0 rooms x 5 nights`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `calculateNights` in `tqweb-adm/js/modules/groups-accommodation.js`. `TripHotel` in `groups-core.js` recalculates the nights from the dates after loading.

---

## TC-13-04 A booking without a hotel of the master, or without dates, is refused, negative

**Verifies** REQ-VAL-003 and REQ-ACC-001: the hotel and the dates are required, and the hotel comes from the master data.

**Test objects.** TO-13, TO-04

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no hotel booking yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-04 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Hotel**, leave **Hotel** empty, and press **Save**. | The notice `Hotel name, check-in and check-out are required` shows. The dialog stays open. |
| 2 | Type `TQA Hotel Nowhere` in **Hotel** without picking from the list. | The field turns amber. |
| 3 | Press **Save**. | The notice `Please select a hotel from the lookup list` shows. The dialog stays open. |
| 4 | Clear **Hotel**, type `TQA Hotel Ma` and pick `TQA Hotel Marina`. Clear **Check-in**, and press **Save**. | The notice `Hotel name, check-in and check-out are required` shows. |
| 5 | Press **Cancel**. | The table still shows `No Hotels Assigned`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveHotel` and `onHotelInputCheck` in `tqweb-adm/js/modules/groups-accommodation.js`.

---

## TC-13-05 A check-out on or before the check-in is refused, negative

**Verifies** REQ-ACC-001, REQ-ACC-002 and REQ-VAL-001: the check-out must come after the check-in, on a new booking and on an edit.

**Test objects.** TO-13

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-05 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_before` | new | The date 13 days after the run, one day before {arrival}. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Hotel** and pick `TQA Hotel Marina`. Set **Check-in** to {arrival} at 14:00 and **Check-out** to {day_before} at 11:00. Press **Save**. | A notice says that the check-out must be after the check-in. The dialog stays open. No booking is added. |
| 2 | Set **Check-out** to {arrival} at 14:00, the same moment as the check-in, and press **Save**. | The same notice shows. No booking is added. |
| 3 | Set **Check-out** to {departure} at 11:00 and press **Save**, then **Cancel** in **Set Up Rooms**. | The notice `Hotel added successfully` shows. The row shows `4` nights. |
| 4 | Open the booking, set **Check-out** to {day_before} at 11:00, and press **Save**. | The same notice as in step 1 shows. After a reload the row still shows {departure} and `4` nights. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveHotel` in `tqweb-adm/js/modules/groups-accommodation.js` and `doWriteHotel` in `GroupApi` check no order of the dates. `calculateNights` shows `0` for a negative stay.

---

## TC-13-06 A booking outside the group's stay is saved with a warning

**Verifies** REQ-VAL-001: hotel dates should be within the group's trip dates, as a warning only.

**Test objects.** TO-13

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-06 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `early_checkin` | new | The date 12 days after the run, two days before {arrival}. |
| `late_checkout` | new | The date 20 days after the run, two days after {departure}. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Hotel** and pick `TQA Hotel Marina`. Set **Check-in** to {early_checkin} at 14:00 and **Check-out** to {departure} at 11:00. Press **Save**. | A warning says that the check-in is before the group's arrival, and lets the user save anyway. |
| 2 | Save anyway, and press **Cancel** in **Set Up Rooms**. | The booking is added with `6` nights. |
| 3 | Open it, set **Check-in** to {arrival} at 14:00 and **Check-out** to {late_checkout} at 11:00, and press **Save**. | A warning says that the check-out is after the group's departure, and lets the user save anyway. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveHotel` in `tqweb-adm/js/modules/groups-accommodation.js` compares no date with the group's dates.

---

## TC-13-07 The booking dialog offers every field of the requirement

**Verifies** REQ-ACC-001: the user can enter the hotel's contact, a confirmation deadline, the contracted room rate and the sale rate, and set each status of a booking: Open, Requested, Quoted, Confirmed and Cancelled. The owner decided on 2026-12-12 that the page follows this list.

**Test objects.** TO-13

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-07 <date of the run>`. |
| `confirm_by` | new | The date 7 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Hotel** and pick `TQA Hotel Marina`. Look at the fields. | Besides the fields of TC-13-01, the dialog has fields for the hotel's contact, the confirmation deadline, the room rate (cost) and the sale rate (price), each for one room and one night. |
| 2 | Open the list **Status**. | It offers exactly Open, Requested, Quoted, Confirmed and Cancelled, in that order. A new booking starts as Open. There is no Pending. |
| 3 | Fill in the contact `Reservations, +971400000013`, the confirmation deadline {confirm_by}, the room rate `300` and the sale rate `375`, and choose **Quoted**. Press **Save**, then **Cancel** in **Set Up Rooms**. Reload and open the booking. | The dialog shows the four values and the status Quoted. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `groups-accommodation.html` has none of these four fields, and its status list is Pending, Requested, Confirmed and Cancelled. `CTripHotel` stores `hotelContacts`, `confirmationDate`, `roomRate` and `saleRate`.

---

## TC-13-08 A booking is edited, and its rooms keep their passengers

**Verifies** REQ-ACC-002: every field can be edited, the user sees a confirmation, and a change of dates does not touch the room assignments.

**Test objects.** TO-13, TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, departing on {departure}, filled it with six passengers with SP-06, and gave it a booking of `TQA Hotel Marina` with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-08 <date of the run>`. |
| `departure` | new | The date 18 days after the run. |
| `late_checkout` | new | The date 19 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Click the row of `TQA Hotel Marina` (not an icon). | The dialog **Edit Hotel** opens with the booking's values, and the buttons **Delete** and **Rooming List** show. The field **Hotel** has a green border. |
| 2 | Set **Check-out** to {late_checkout} at 11:00, **Meal Plan** to **Half Board** and **Notes** to `Late check-out agreed`. Press **Save**. | The dialog closes without **Set Up Rooms**, and the notice `Hotel updated successfully` shows. The row shows {late_checkout} and `5` nights. |
| 3 | Press the door icon **Rooming List** of the row. | The three rooms still hold two passengers each, the same as before the change. |
| 4 | Press **Back to Accommodation**, reload, and open the booking again. | It shows {late_checkout}, `5` nights, **Half Board** and `Late check-out agreed`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openEditHotelModal` and `saveHotel` in `tqweb-adm/js/modules/groups-accommodation.js`. The meal plan is not stored (TC-13-01).

---

## TC-13-09 The list shows the bookings in order of check-in, with their rooms

**Verifies** REQ-ACC-003: the bookings are listed with the hotel, the dates and the nights, the user can open one, and the selected one is highlighted.

**Test objects.** TO-13

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-09 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_three` | new | The date 16 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add `TQA Hotel Marina` from {day_three} at 14:00 to {departure} at 11:00. Press **Cancel** in **Set Up Rooms**. | One row, with `2` nights. |
| 2 | Add `TQA Hotel Desert` from {arrival} at 14:00 to {day_three} at 11:00. Press **Continue** in **Set Up Rooms**, create two rooms with **Auto-Add**, and press **Back to Accommodation**. | Two rows. `TQA Hotel Desert` comes first, with `2` nights and the door showing `2`. `TQA Hotel Marina` comes second, with the door showing `0`. The count shows 2. |
| 3 | Press the pencil **Edit** of `TQA Hotel Marina`, and look at the table behind the dialog. | The row of `TQA Hotel Marina` is highlighted as the booking being edited. |
| 4 | Press **Cancel** and press **Back to Summary**. | The card **Accommodation** lists `TQA Hotel Desert` with `2 rooms x 2 nights` and `TQA Hotel Marina` with `0 rooms x 2 nights`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `loadGroupData` and `renderHotelTable` in `tqweb-adm/js/modules/groups-accommodation.js`. The edit happens in a dialog, and no row is marked.

---

## TC-13-10 A booking is deleted with its rooms, after a confirmation

**Verifies** REQ-ACC-004: the user deletes a hotel booking after confirming, is warned that it has rooms, and its rooms go with it.

**Test objects.** TO-13, TO-14

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a booking of `TQA Hotel Marina` with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-10 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the bin **Delete** of `TQA Hotel Marina`. | The dialog **Delete Hotel** asks `Are you sure you want to delete hotel "TQA Hotel Marina"? This will also delete all rooms.`, with **Cancel** and **Delete**. |
| 2 | Press **Cancel**. | The booking is still listed. |
| 3 | Press the bin again, then **Delete**. | The notice `Hotel deleted successfully` shows. The page shows `No Hotels Assigned`. |
| 4 | Reload the page. | It still shows `No Hotels Assigned`. |
| 5 | Press **Back to Summary**. | The card **Accommodation** reads `No hotels assigned`, the financial summary has no line of `TQA Hotel Marina`, and the schedule has no check-in or check-out. |
| 6 | Press **Passengers**. | The column **Room** shows `-` for every passenger. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `confirmDelete`, `deleteHotel` and `doDeleteHotel` in `tqweb-adm/js/modules/groups-accommodation.js` call `groups/hotel/delete`, which `GroupApi` does not have and `config/api-roles.properties` does not list.

---

## TC-13-11 A cancelled booking leaves the totals, the quotation and the schedule

**Verifies** REQ-FIN-001, REQ-QTE-001 and the status of a booking (REQ-ACC-001): a hotel booking set to Cancelled stays on the financial summary as a line marked cancelled (owner's decision of 2026-12-12) but no longer counts in the group's costs and prices, is not quoted to the partner, and is not on the schedule.

**Test objects.** TO-13, TO-17

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-10

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it the priced items of SP-10, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-11 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open the booking of `TQA Hotel Marina`, set **Status** to **Cancelled**, and press **Save**. | The notice `Hotel updated successfully` shows, and the row has a red badge `CANCELLED`. |
| 2 | Press **Back to Summary** and look at the **Financial Summary**. | The line of `TQA Hotel Marina` is still there, marked `Cancelled`, and is left out of the totals. The total shows `1050.00`, `1400.00` and `350.00`. |
| 3 | Look at the section **Schedule**. | It has no `Check-in: TQA Hotel Marina` and no `Check-out: TQA Hotel Marina`. |
| 4 | Press **Quote**, then **Itemized prices**. | The quotation has no line of `TQA Hotel Marina`. **Total amount** reads `AED 1,400.00`. |
| 5 | On **Incoming Groups**, look at the schedule. | It has no check-in or check-out of the cancelled booking. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `createFinancialSummary` in `tqweb-adm/js/modules/groups-summary.js` and `buildScheduleEvents` in `groups-core.js` take every booking and every room, whatever the booking's status.

---

## TC-13-12 The status badge of a booking has the colour of its status

**Verifies** the status badges of the accommodation page (`implementation.md`, section 5.7), for the statuses of REQ-ACC-001.

**Test objects.** TO-13

**Priority.** Low

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-12 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add `TQA Hotel Marina` with **Status** **Open**, and press **Cancel** in **Set Up Rooms**. | The badge reads `OPEN` in grey. |
| 2 | Set the status to **Requested**, then **Quoted**, then **Confirmed**, then **Cancelled**, saving each time. | The badge reads `REQUESTED` in amber, `QUOTED` in a colour of its own (neither grey, amber, green nor red), `CONFIRMED` in green, then `CANCELLED` in red. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `getHotelStatusClass` in `tqweb-adm/js/modules/groups-accommodation.js` knows PENDING, REQUESTED, CONFIRMED and CANCELLED. The list **Status** of `groups-accommodation.html` has no Open and no Quoted.

---

## TC-13-13 Closing the booking dialog with unsaved changes warns first

**Verifies** REQ-UX-001: the page warns before changes are lost, with the choices Save and Continue, Discard and Continue, and Cancel.

**Test objects.** TO-13, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and gave it a booking of `TQA Hotel Marina` with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-13 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open the booking, set **Notes** to `Changed`, and press **Cancel**. | A warning asks what to do with the unsaved change, offering Save and Continue, Discard and Continue, and Cancel. |
| 2 | Choose Discard and Continue, and open the booking again. | **Notes** does not read `Changed`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** No groups page tracks unsaved changes (see TC-10-16).

---

## TC-13-14 The rates of a booking are the defaults of its new rooms

**Verifies** REQ-ACC-001 with the owner's decision of 2026-12-12: the contracted room rate and the sale rate of a hotel booking are proposed as the cost and the price of each new room of that booking. Each room can still be given its own amounts.

**Test objects.** TO-13, TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no hotel booking yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-13-14 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Hotel**, pick `TQA Hotel Marina`, keep the proposed dates, and fill in the room rate `300` and the sale rate `375`. Press **Save**, then **Continue** in **Set Up Rooms**. | The page **Rooming List** of `TQA Hotel Marina` opens. |
| 2 | Press **Auto-Add**. | The dialog **Auto-Add Rooms** proposes **Cost per Room** `300` and **Price per Room** `375`. |
| 3 | Create two rooms of the type **Double** with the proposed amounts. Open the first room with its **Edit** icon. | **Cost** reads `300` and **Price** reads `375`. Press **Cancel**. |
| 4 | Press **Add Room**. | The dialog proposes **Cost** `300` and **Price** `375`. |
| 5 | Set **Price** to `400` and save the room. | The new room has the price `400`. The two earlier rooms keep `375`. |
| 6 | Press **Back to Accommodation**, open the booking, set the sale rate to `390`, and press **Save**. Open the **Rooming List** again. | The three existing rooms keep their prices `375`, `375` and `400`. A change of the booking's rate does not rewrite rooms already made. |
| 7 | Press **Auto-Add**. | It proposes **Price per Room** `390`. Press **Cancel**. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `groups-accommodation.html` has no field for the rates (TC-13-07). `openAutoAddModal` in `tqweb-adm/js/modules/groups-rooming.js` sets **Cost per Room** and **Price per Room** to `0`. `CTripHotel` stores `roomRate` and `saleRate`.
