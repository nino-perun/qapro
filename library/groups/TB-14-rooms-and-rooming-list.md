# TB-14 The rooms of a hotel booking and the rooming list

This book is for the tester who checks the page **Rooming List** (`groups-rooming.html`) of the admin portal: adding, editing and deleting the rooms of a hotel booking, **Auto-Add**, and assigning passengers to rooms. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first.

The hotel bookings themselves are in TB-13, including the booking's rates as the defaults of new rooms (TC-13-14). The amounts of rooms in the financial summary, counted per room per night, are in TB-11. Copying a rooming list from one hotel to another exists only for outbound groups and comes in wave 2. The refusals of roles and of the other tenant are in TB-18.

## What the page shows

1. The heading `Rooming List - ` and the hotel's name, with the buttons **Add Room** (`#btnAddRoom`) and **Auto-Add** (`#btnAutoAdd`).
2. A line with the check-in, the check-out, the nights, the number of rooms and the passengers assigned, such as `4/6 passengers assigned`.
3. A card for each room. Its header has the room type, a badge with the passengers and the capacity, such as `1/2`, and the icons **Edit** (pencil) and **Delete** (bin). Its body has `Room #` and the number, badges for the view and `Extra Bed`, the names of the passengers each with an `x` to remove them, the button **Assign Passenger** while the room is not full, and the line `Cost: 300.00 | Price: 375.00`.
4. With no room, the page shows `No Rooms` and a second **Add Room**.
5. The dialog **New Room** or **Edit Room** has the fields Room Type *, Room Number (filled in by the page, read-only), Capacity, View, Extra Bed, Cost, Price and Notes, and the buttons **Delete** (when editing), **Cancel** and **Save Room** (`#btnSaveRoom`).
6. The dialog **Auto-Add Rooms** has Room Type, Number of Rooms, Cost per Room and Price per Room, and the buttons **Cancel** and **Create Rooms**.
7. The dialog **Assign Passenger** lists the passengers of the group who have no room in this hotel, and has the button **Close**. A click on a name assigns the passenger at once.

The capacity of a room counts one more when it has an extra bed. Unless the user changes it, the capacity follows the room type: Single 1, Double 2, Twin 2, Triple 3, Quad 4, Suite 2. The room types are those of REQ-ROOM-001 as updated on 2026-12-12: Single, Double, Twin, Triple, Quad and Suite.

## The common preconditions

Unless a case says otherwise, `GRP-AGENT` made the group of the case with SP-05, filled it with six passengers with SP-06, and added a booking of `TQA Hotel Marina` for the group's dates with steps 1 and 2 of SP-07, pressing **Cancel** in **Set Up Rooms**. The booking has no room yet. SP-06 names the passengers `Ada Testone`, `Ben Testtwo` and `Passenger 3` to `Passenger 6`.

---

## TC-14-01 A room is added by hand and keeps every field

**Verifies** REQ-ROOM-001: a room of a hotel booking is created with its type, capacity, extra bed, cost and price per room per night, and notes.

**Test objects.** TO-14

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. The common preconditions of this book, for the group {group_name}.
2. The tester is signed in as `GRP-AGENT`, on **Group Accommodation** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-01 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the door icon **Rooming List** of `TQA Hotel Marina`. | The page **Rooming List** opens with the heading `Rooming List - TQA Hotel Marina`, `No Rooms`, `0 rooms` and `0/6 passengers assigned`. |
| 2 | Press **Add Room**. | The dialog **New Room** opens with **Room Type** **Double**, **Room Number** `1` and **Capacity** `2`. |
| 3 | Set **View** to **Sea View**, tick **Extra Bed**, fill in **Cost** `300`, **Price** `375` and **Notes** `Connecting door`. Press **Save Room**. | The notice `Room added successfully` shows. A card reads `Double` with the badge `0/3`, `Room #1`, the badges `SEA` and `Extra Bed`, `No passengers assigned`, the button **Assign Passenger** and `Cost: 300.00` and `Price: 375.00`. The header reads `1 rooms`. |
| 4 | Reload the page. | The card is unchanged, including the badge `SEA`. |
| 5 | Press the pencil **Edit** of the card. | The dialog **Edit Room** shows **Double**, `1`, `2`, **Sea View**, **Extra Bed** ticked, `300`, `375` and `Connecting door`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAddRoomModal` and `saveRoom` in `tqweb-adm/js/modules/groups-rooming.js`. The endpoint `groups/triproom/write`. The mapping `TripRoom` in `config/entities/group-entities.xml` has no field for the view.

---

## TC-14-02 The room type proposes the capacity, and rooms are numbered in sequence

**Verifies** REQ-ROOM-001: the user chooses the room type and the capacity. The page proposes the capacity of the type and numbers the rooms.

**Test objects.** TO-14

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. The common preconditions of this book, for the group {group_name}.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-02 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Room** and choose, one after the other, **Single**, **Twin**, **Triple**, **Quad** and **Suite** in **Room Type**. | **Capacity** changes to `1`, `2`, `3`, `4` and `2`. |
| 2 | Choose **Triple**, set **Capacity** to `2`, and press **Save Room**. | The card reads `Triple` with the badge `0/2`. |
| 3 | Try to type into **Room Number** of a new room. | The field cannot be changed. |
| 4 | Add a **Single** room, then a **Quad** room. | The cards read `Room #2` and `Room #3`. |
| 5 | Delete `Room #2` (TC-14-09 has the details), and add a **Twin** room. | The new card reads `Room #4`. No number is used twice. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `getDefaultCapacity`, `updateCapacityDefault` and `getNextRoomNumber` in `tqweb-adm/js/modules/groups-rooming.js`.

---

## TC-14-03 Auto-Add creates the rooms that the unassigned passengers need

**Verifies** REQ-ROOM-006: Auto-Add counts the rooms from the passengers without a room, creates rooms of two, and leaves them ready for assignment.

**Test objects.** TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. The common preconditions of this book, for the group {group_name}.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-03 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Auto-Add**. | The dialog **Auto-Add Rooms** shows **Room Type** **Double** and **Number of Rooms** `3`, six unassigned passengers in rooms of two. |
| 2 | Fill in **Cost per Room** `300` and **Price per Room** `375`, and press **Create Rooms**. | The notice `Created 3 room(s)` shows. Three cards `Double`, `0/2`, numbered `Room #1` to `Room #3`, each with `Cost: 300.00` and `Price: 375.00` and **Assign Passenger**. The header reads `3 rooms`. |
| 3 | Assign `Ada Testone` and `Ben Testtwo` to `Room #1` (TC-14-04 has the details). Press **Auto-Add** again. | **Number of Rooms** shows `2`: four passengers are still without a room. |
| 4 | Choose **Triple** and set **Number of Rooms** to `1`. Press **Create Rooms**. | A fourth card `Triple`, `0/3`, `Room #4`. |
| 5 | Reload the page. | Four cards, the same as before the reload. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAutoAddModal`, `confirmAutoAdd` and `getUnassignedPax` in `tqweb-adm/js/modules/groups-rooming.js`.

---

## TC-14-04 Passengers are assigned to a room and leave the list of unassigned

**Verifies** REQ-ROOM-002 and REQ-ROOM-005: the user sees the unassigned passengers, assigns them to a room, the room's count follows, and the count of passengers without a room is shown.

**Test objects.** TO-14, TO-12

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. The common preconditions of this book, for the group {group_name}.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-04 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Create two **Double** rooms with **Auto-Add**, setting **Number of Rooms** to `2`. | Two cards, `0/2` each. |
| 2 | Press **Assign Passenger** in `Room #1`. | The dialog **Assign Passenger** lists the six passengers: `Ada Testone`, `Ben Testtwo` and `Passenger 3` to `Passenger 6`. |
| 3 | Click `Ada Testone`. | The notice `Passenger assigned` shows. `Ada Testone` leaves the list of the dialog, which stays open. Behind it, the card of `Room #1` shows `Ada Testone` and the badge `1/2`, and the header reads `1/6 passengers assigned`. |
| 4 | Click `Ben Testtwo`, and press **Close**. | The card shows both names and the badge `2/2`. Its button **Assign Passenger** is gone. The header reads `2/6 passengers assigned`. |
| 5 | Press **Assign Passenger** in `Room #2`. | The dialog lists only `Passenger 3` to `Passenger 6`. |
| 6 | Click `Passenger 3`, press **Close**, and reload the page. | `Room #1` holds `Ada Testone` and `Ben Testtwo`, `Room #2` holds `Passenger 3`. The header reads `3/6 passengers assigned`. |
| 7 | Press **Back to Accommodation**, then **Back to Summary**. | The card **Accommodation** lists `TQA Hotel Marina` with `2 rooms x 4 nights`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAssignPax`, `refreshAssignPaxList`, `assignPax` and `updateCounts` in `tqweb-adm/js/modules/groups-rooming.js`. The endpoint `groups/triproom/updatepaxlist`.

---

## TC-14-05 A room takes no more passengers than its capacity and extra bed, negative

**Verifies** REQ-ROOM-002: the system prevents assigning more passengers than the room's capacity plus the extra bed.

**Test objects.** TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. The common preconditions of this book, for the group {group_name}.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-05 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add one **Double** room with **Add Room**, without an extra bed. Press **Assign Passenger** in it and click `Ada Testone`, then `Ben Testtwo`. | The badge reads `2/2`. The dialog shows the warning `Room capacity reached (2/2)`. |
| 2 | In the same dialog, click `Passenger 3`. | The passenger is not assigned. A message says that the room is full. The badge still reads `2/2`. |
| 3 | Press **Close** and reload the page. | The room holds two passengers. The header reads `2/6 passengers assigned`. |
| 4 | Open the room with the pencil **Edit**, tick **Extra Bed**, and press **Save Room**. | The notice `Room updated successfully` shows. The badge reads `2/3`, and **Assign Passenger** is back. |
| 5 | Assign `Passenger 3`. | The badge reads `3/3`, and **Assign Passenger** is gone. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `refreshAssignPaxList` in `tqweb-adm/js/modules/groups-rooming.js` shows the warning but keeps every name clickable. `assignPax` and `GroupManagerFacade.updateRoomPaxList` compare nothing with the capacity.

---

## TC-14-06 A passenger is in at most one room of a hotel, even from two windows, negative

**Verifies** REQ-ROOM-002: the system prevents assigning a passenger to two rooms of the same hotel. A passenger may have a room in each of two hotels.

**Test objects.** TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. The common preconditions of this book, for the group {group_name}. The booking has two **Double** rooms, made with **Auto-Add**.
2. The tester is signed in as `GRP-AGENT` in two browser windows, both on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-06 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | In window A, press **Assign Passenger** in `Room #1`. Leave the dialog open. | The dialog lists `Ada Testone`. |
| 2 | In window B, assign `Ada Testone` to `Room #2`. | The card of `Room #2` in window B shows `Ada Testone`. |
| 3 | In window A, click `Ada Testone`. | The assignment is refused with a message that the passenger already has a room in this hotel. |
| 4 | Reload window A. | `Ada Testone` is in `Room #2` only. The header reads `1/6 passengers assigned`. |
| 5 | In window A, go to **Group Accommodation**, add a booking of `TQA Hotel Desert` for the group's dates, press **Continue** in **Set Up Rooms**, create one **Double** room, and assign `Ada Testone` to it. | `Ada Testone` is assigned. A room in another hotel is allowed. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `getUnassignedPax` in `tqweb-adm/js/modules/groups-rooming.js` hides passengers who have a room in this hotel, as loaded by this window. `GroupManagerFacade.updateRoomPaxList` checks only the room being changed.

---

## TC-14-07 A passenger is removed from a room and is free again

**Verifies** REQ-ROOM-002: the user removes a passenger from a room, the room's count follows, and the passenger is back among the unassigned.

**Test objects.** TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a booking of `TQA Hotel Marina` with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-07 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the cards. | Three cards `Double`, `2/2`, without **Assign Passenger**. The header reads `6/6 passengers assigned`. |
| 2 | Press the `x` next to `Ben Testtwo` in `Room #1`. | The notice `Passenger removed from room` shows. The card shows only `Ada Testone`, the badge `1/2` and **Assign Passenger**. The header reads `5/6 passengers assigned`. |
| 3 | Press **Assign Passenger** in `Room #2`. | The dialog shows the warning `Room capacity reached (2/2)` and lists `Ben Testtwo` only. Press **Close**. |
| 4 | Reload the page. | `Room #1` holds `Ada Testone` only. The header reads `5/6 passengers assigned`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `removePaxFromRoom` in `tqweb-adm/js/modules/groups-rooming.js`. The endpoint `groups/triproom/updatepaxlist`.

---

## TC-14-08 A room is edited and keeps its passengers

**Verifies** REQ-ROOM-003: the user changes the capacity, the extra bed, the type, the cost and price, and the notes, and the change is saved.

**Test objects.** TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a booking of `TQA Hotel Marina` with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-08 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the pencil **Edit** of `Room #2`. | The dialog **Edit Room** opens with **Double**, `2` and the button **Delete**. |
| 2 | Choose **Twin**, tick **Extra Bed**, set **Cost** `320`, **Price** `390` and **Notes** `Ground floor`, and press **Save Room**. | The notice `Room updated successfully` shows. The card reads `Twin`, `2/3`, `Extra Bed`, `Cost: 320.00` and `Price: 390.00`, and still holds its two passengers. |
| 3 | Open `Room #2` again, untick **Extra Bed**, set **Capacity** to `3`, and press **Save Room**. | The card reads `Twin` and `2/3`, without `Extra Bed`. |
| 4 | Reload the page and open `Room #2`. | The dialog shows **Twin**, `3`, **Extra Bed** not ticked, `320`, `390` and `Ground floor`. The room still holds its two passengers. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `editRoom` and `saveRoom` in `tqweb-adm/js/modules/groups-rooming.js`.

---

## TC-14-09 A room is deleted after a confirmation, and its passengers are free again

**Verifies** REQ-ROOM-004: the user deletes a room after confirming, its passengers return to the unassigned, and the room leaves the list.

**Test objects.** TO-14, TO-03

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a booking of `TQA Hotel Marina` with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-09 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the bin **Delete** on the card of `Room #3`. | The dialog **Delete Room** asks `Are you sure you want to delete this room?`, with **Cancel** and **Delete**. |
| 2 | Press **Cancel**. | Three cards remain. |
| 3 | Press the bin of `Room #3` again, then **Delete**. | The notice `Room deleted successfully` shows. Two cards remain. The header reads `2 rooms` and `4/6 passengers assigned`. |
| 4 | Add a **Double** room with **Add Room**, and press **Assign Passenger** in it. | The new card reads `Room #3`. The dialog lists `Passenger 5` and `Passenger 6`. Press **Close**. |
| 5 | Open `Room #2` with the pencil **Edit**, press **Delete** in the dialog, then **Delete** in the confirmation. | The notice `Room deleted successfully` shows. The header reads `2/6 passengers assigned`. |
| 6 | Reload the page. | `Room #1` and the new `Room #3` of step 4 remain. `Passenger 3` to `Passenger 6` have no room. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `confirmDeleteRoom`, `deleteRoom` and `doDeleteRoom` in `tqweb-adm/js/modules/groups-rooming.js`. `NTSGroupService.deleteTripRoom` removes the room's passengers before the room.

---

## TC-14-10 Auto-Add refuses a number of rooms outside 1 to 50, negative

**Verifies** the limits of Auto-Add (REQ-ROOM-006).

**Test objects.** TO-14

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. The common preconditions of this book, for the group {group_name}.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-10 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Auto-Add**, set **Number of Rooms** to `51`, and press **Create Rooms**. | The notice `Please enter a number between 1 and 50` shows. No room is created. |
| 2 | Press **Auto-Add**, set **Number of Rooms** to `-1`, and press **Create Rooms**. | The same notice shows. No room is created. |
| 3 | Look at the page. | It still shows `No Rooms`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `confirmAutoAdd` in `tqweb-adm/js/modules/groups-rooming.js`. A number that is not a number, or `0`, becomes `1`.

---

## TC-14-11 Closing the room dialog with unsaved changes warns first

**Verifies** REQ-UX-001: the page warns before changes are lost, with the choices Save and Continue, Discard and Continue, and Cancel.

**Test objects.** TO-14, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a booking of `TQA Hotel Marina` with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-11 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `Room #1`, set **Notes** to `Changed`, and press **Cancel**. | A warning asks what to do with the unsaved change, offering Save and Continue, Discard and Continue, and Cancel. |
| 2 | Choose Discard and Continue, and open `Room #1` again. | **Notes** does not read `Changed`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** No groups page tracks unsaved changes (see TC-10-16).

---

## TC-14-12 Text that looks like markup shows as text on the rooming list

**Verifies** the rule of the admin portal that text entered by a user is shown as text (CLAUDE.md: `escapeHtml()` before inserting user data). It guards the room cards and the dialog **Assign Passenger**.

**Test objects.** TO-14, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and added a booking of `TQA Hotel Marina` with steps 1 and 2 of SP-07, pressing **Cancel** in **Set Up Rooms**. The group has no passenger.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-12 <date of the run>`. |
| `marked_name` | literal | `<b>Bold</b>` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add a passenger with **First Name** {marked_name} and **Last Name** `Markup`. | The passenger is added. |
| 2 | Press **Back to Summary**, then **Accommodation**, then the door icon **Rooming List** of `TQA Hotel Marina`. Add a **Double** room. | The card `Room #1` shows. |
| 3 | Press **Assign Passenger**. | The dialog lists `<b>Bold</b> Markup` with the angle brackets as text. |
| 4 | Click it, and press **Close**. | The card shows `<b>Bold</b> Markup` with the angle brackets as text. Nothing is bold. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderRoomCards` and `refreshAssignPaxList` in `tqweb-adm/js/modules/groups-rooming.js` escape the names and the room number.

---

## TC-14-13 The capacity of a room cannot drop below its passengers, negative

**Verifies** REQ-ROOM-003 with the owner's decision of 2026-12-12: a change of capacity, extra bed or room type that leaves the room with fewer places than passengers is refused with the error `Remove passengers first`.

**Test objects.** TO-14

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a booking of `TQA Hotel Marina` with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Rooming List** of `TQA Hotel Marina` in {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-14-13 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `Room #1` with the pencil **Edit**, set **Capacity** to `1`, and press **Save Room**. | The error `Remove passengers first` shows. The dialog stays open. |
| 2 | Press **Cancel**, and look at the card. | It still reads `Double` and `2/2`. |
| 3 | Open `Room #1`, choose **Single** in **Room Type** (the capacity becomes `1`), and press **Save Room**. | The same error shows. After **Cancel**, the card still reads `Double`. |
| 4 | Open `Room #2`, tick **Extra Bed**, and press **Save Room**. Remove `Passenger 5` from `Room #3` with its `x`, then press **Assign Passenger** in `Room #2` and click `Passenger 5`. | The card of `Room #2` reads `3/3` with `Extra Bed`. |
| 5 | Open `Room #2`, untick **Extra Bed**, and press **Save Room**. | The error `Remove passengers first` shows. |
| 6 | Press **Cancel** and reload the page. | `Room #1` reads `Double`, `2/2`. `Room #2` reads `3/3` with `Extra Bed`. |
| 7 | Remove `Ben Testtwo` from `Room #1` with its `x`. Open `Room #1`, set **Capacity** to `1`, and press **Save Room**. | The notice `Room updated successfully` shows. The card reads `1/1`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `saveRoom` in `tqweb-adm/js/modules/groups-rooming.js` checks only the room type. `doWriteRoom` in `GroupApi` and `GroupManagerFacade` compare nothing with the passengers of the room.
