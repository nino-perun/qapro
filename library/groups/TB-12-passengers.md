# TB-12 The passengers of a group

This book is for the tester who checks the page **Group Passengers** (`groups-passengers.html`) of the admin portal: adding, editing and deleting passengers, the calculated age, the placeholders of **Autofill**, the Excel template and the Excel import. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first.

The rooms of passengers are in TB-14, and the passengers of a booking made from a group in TB-11. The refusals of roles and of the other tenant are in TB-18. The Excel export of passengers and the visa checks exist only for outbound groups and come in wave 2.

## What the page shows

1. The heading **Passenger Management**, with the buttons **Add Passenger** (`#btnAddPax`), **Autofill** (`#btnAutofill`), **Download Template** (`#btnDownloadTemplate`) and **Import from Excel** (`#btnUploadPax`).
2. A line with the group's name, its status badge and the number of passengers, such as `6 passengers`.
3. A table with the columns #, Name, DOB, Gender, Nationality, Passport, Passport Expiry, Phone, Email, Room and Actions. Actions holds a pencil (**Edit**) and a bin (**Delete**). A click on a row opens the passenger too. A lead passenger has a badge `Lead` after the name.
4. With no passenger, the page shows `No Passengers` and a second **Add Passenger**.
5. The dialog **New Passenger** or **Edit Passenger** has the fields Title, First Name *, Middle Name, Last Name *, Date of Birth, Gender, Age, Nationality, Passport Number, Passport Expiry, Passport Issue Date, Lead Passenger, Phone, Email and Notes, and the buttons **Delete** (when editing), **Cancel** and **Save** (`#btnSavePax`).

## The files of the import cases

Make these files with any spreadsheet program and save them as Excel workbooks (`.xlsx`), with one sheet. The simplest way is to download the template (TC-12-10) and replace its two example rows with the rows below: the examples are there only to show the form. Row 1 holds the headings of the template: `First Name*`, `Last Name*`, `Gender (M/F)`, `Date of Birth (yyyy-MM-dd)`, `Nationality`, `Passport Number`, `Passport Expiry (yyyy-MM-dd)`, `Phone`, `Email`, `Age`, `Notes`, `Emergency Contact`, `Emergency Tel`, `Visa Required`, `Visa Status`. The data starts in row 2, in the columns A to O. Leave a column empty where the tables below give no value. Format the columns D and G as text before you type, so that the program keeps the dates as typed. The files can be kept and used again in later runs.

**File A, `tqa-pax-a.xlsx`**, three good rows. In row 2 only, also fill in the columns L to O: **Emergency Contact** `Hans Importone`, **Emergency Tel** `+491700000101`, **Visa Required** `YES` and **Visa Status** `APPROVED`.

| Row | First | Last | Gender | Date of birth | Nationality | Passport | Expiry | Phone | Email | Age | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | `Ann` | `Importone` | `F` | `1980-04-10` | `Germany` | `TQA000101` | `2031-04-09` | `+971500000101` | `ann.importone@example.com` | `46` | `Vegetarian` |
| 3 | `Ben` | `Importtwo` | `M` | `1975-09-01` | `Germany` | `TQA000102` | `2030-08-31` | `+971500000102` | | `51` | |
| 4 | `Cara` | `Importthree` | `F` | `2018-02-14` | `Germany` | `TQA000103` | `2029-02-13` | | | `8` | `Child` |

**File B, `tqa-pax-b.xlsx`**, the rows of file A with two changes, and one more row:

| Row | Change |
|---|---|
| 2 to 4 | As in file A, except that the phone of `Ben Importtwo` in row 3 is `+971500000222`. |
| 5 | `Ben`, `Importtwo`, `M`, `1990-01-20`, `Germany`, `TQA000199`, `2032-01-19`: another person with the same name and another passport. |

**File C, `tqa-pax-c.xlsx`**, one good row and three faulty ones:

| Row | First | Last | Gender | Date of birth | Passport | The fault |
|---|---|---|---|---|---|---|
| 2 | `Dan` | `Importfour` | `M` | `1982-01-01` | `TQA000104` | None |
| 3 | | `Importfive` | `F` | `1983-02-02` | `TQA000105` | No first name |
| 4 | `Eve` | `Importsix` | `X` | `1984-03-03` | `TQA000106` | A gender that is neither M nor F |
| 5 | `Fay` | `Importseven` | `F` | `15/06/1985` | `TQA000107` | A date in another form |

**File D, `tqa-pax-d.csv`**: any text file saved with the ending `.csv`.

**File E, `tqa-pax-e.xlsx`**: the heading row and 501 data rows, each with `Bulk` in column A and `Row` in column B.

---

## TC-12-01 A new passenger keeps every field after a reload

**Verifies** REQ-PAX-001 and REQ-PAX-003. A passenger is added with all the details the dialog offers, and every detail is saved.

**Test objects.** TO-12

**Priority.** Critical

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no passenger yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Summary** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-01 <date of the run>`. |
| `birth_date` | literal | `1984-05-20` |
| `passport_expiry` | new | The date three years after the run. |
| `passport_issue` | new | The date seven years before the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Passengers**. | The page **Group Passengers** opens. It shows `No Passengers` and `0 passengers`. |
| 2 | Press **Add Passenger** (`#btnAddPax`). | The dialog **New Passenger** opens with empty fields. |
| 3 | Fill in **Title** **Mrs**, **First Name** `Test`, **Middle Name** `Middle`, **Last Name** `Alpha`, **Date of Birth** {birth_date}, **Gender** **Female**, **Age** `42`, **Nationality** `Germany`, **Passport Number** `TQA000001`, **Passport Expiry** {passport_expiry}, **Passport Issue Date** {passport_issue}, tick **Lead Passenger**, **Phone** `+971500000001`, **Email** `test.alpha@example.com` and **Notes** `Window seat`. Press **Save**. | The dialog closes and the notice `Passenger added successfully` shows. The table has one row: `Mrs Test Middle Alpha` with the badge `Lead`, `Female`, `Germany`, `TQA000001`, `+971500000001` and `test.alpha@example.com`. The count shows 1. |
| 4 | Reload the page. | The row still reads `Mrs Test Middle Alpha` with the badge `Lead`. |
| 5 | Press the pencil **Edit** of the row. | The dialog **Edit Passenger** shows every value of step 3, including **Title** **Mrs**, **Middle Name** `Middle`, **Passport Issue Date** {passport_issue} and **Lead Passenger** ticked. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `savePax` in `tqweb-adm/js/modules/groups-passengers.js`. The endpoint `groups/pax/write`. The fields of `CTripPax` and its mapping `TripPax` in `config/entities/group-entities.xml`.

---

## TC-12-02 The age is calculated from the date of birth

**Verifies** REQ-PAX-001 and REQ-PAX-003: the system calculates the age from the date of birth, and again when the date changes. The summary counts children by that age.

**Test objects.** TO-12, TO-17

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no passenger yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-02 <date of the run>`. |
| `child_birth` | new | The date eight years and two months before the run. |
| `adult_birth` | new | The date thirty years and two months before the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Passenger**. Fill in **First Name** `Test`, **Last Name** `Child` and **Date of Birth** {child_birth}. Leave **Age** as it is. | **Age** shows `8` as soon as the date is entered. |
| 2 | Press **Save**, and open the passenger again with the pencil **Edit**. | **Age** shows `8`. |
| 3 | Press **Back to Summary** and look at the card **Group Info**. | It reads `0 Adults, 1 Children`. |
| 4 | Go back to **Passengers**. Open `Test Child`, set **Date of Birth** to {adult_birth}, and press **Save**. Open the passenger again. | **Age** shows `30`. |
| 5 | Press **Back to Summary** and look at the card **Group Info**. | It reads `1 Adults, 0 Children`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** The field **Age** of `groups-passengers.html` is typed by hand, and nothing in `groups-passengers.js` or `GroupManagerFacade` calculates it. `renderGroupInfoCard` in `groups-summary.js` counts a passenger under 12 as a child.

---

## TC-12-03 A passenger without a first or last name is refused, negative

**Verifies** REQ-VAL-003 and REQ-PAX-001: the first and last names are required, with a clear message.

**Test objects.** TO-12

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-03 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Add Passenger**. Fill in **Last Name** `Alpha` only and press **Save**. | The notice `First name and last name are required` shows. The dialog stays open. |
| 2 | Clear **Last Name**, fill in **First Name** `Test`, and press **Save**. | The same notice shows. The dialog stays open. |
| 3 | Type three spaces into **Last Name** and press **Save**. | The same notice shows. |
| 4 | Press **Cancel**. | The table has no passenger, and the count reads `0 passengers`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `savePax` in `tqweb-adm/js/modules/groups-passengers.js`.

---

## TC-12-04 A passenger is edited from the list

**Verifies** REQ-PAX-003 and REQ-PAX-004: the user opens a passenger from the list, changes any field, sees a confirmation, and the change is saved.

**Test objects.** TO-12

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and filled it with six passengers with SP-06.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-04 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Click the row `Passenger 3` (not an icon). | The dialog **Edit Passenger** opens with **First Name** `Passenger` and **Last Name** `3`, and the button **Delete** shows. |
| 2 | Set **First Name** to `Carl`, **Last Name** to `Edited`, **Gender** to **Male**, **Phone** to `+971500000003`, and press **Save**. | The notice `Passenger updated successfully` shows. Row 3 reads `Carl Edited`, `Male`, `+971500000003`. |
| 3 | Press the pencil **Edit** of row 4, then **Cancel** without changing anything. | The dialog closes. Row 4 still reads `Passenger 4`. |
| 4 | Reload the page. | Row 3 reads `Carl Edited`, `Male`, `+971500000003`. The count reads `6 passengers`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `onRowClick`, `openEditPaxModal` and `savePax` in `tqweb-adm/js/modules/groups-passengers.js`.

---

## TC-12-05 The list shows each passenger with full dates, the room, and the passenger being edited

**Verifies** REQ-PAX-004: the passengers are shown in a table, the selected passenger is highlighted, and the list follows additions and removals. The table's own columns DOB, Passport Expiry and Room show what their headings say.

**Test objects.** TO-12, TO-14

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a hotel booking with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-05 <date of the run>`. |
| `passport_expiry` | new | The date three years after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the table. | Six rows numbered 1 to 6, in the order the passengers were made. The count reads `6 passengers`. |
| 2 | Open the first passenger, set **Passport Expiry** to {passport_expiry}, and press **Save**. | The column **DOB** of row 1 shows its date of birth with the year, and **Passport Expiry** shows {passport_expiry} with the year. |
| 3 | Look at the column **Room**. | Each passenger shows the number of the room SP-07 gave them, the same number as on the page **Rooming List**. |
| 4 | Press the pencil **Edit** of row 2, and look at the table behind the dialog. | Row 2 is highlighted as the passenger being edited. |
| 5 | Press **Cancel**, then **Add Passenger**, and add `Test Seventh`. | A seventh row appears at once, and the count reads `7 passengers`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderPaxTable` in `tqweb-adm/js/modules/groups-passengers.js` writes the dates with `GroupUtils.formatShortDate`, which gives the day and month only, and the room as `Room` and `pax.roomId`, which the passengers loaded from the server do not carry.

---

## TC-12-06 Autofill makes placeholders for the passengers still missing

**Verifies** REQ-PAX-002: Autofill creates as many placeholders as the group size less the passengers already there, named in sequence, and each can be edited afterwards.

**Test objects.** TO-12

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, for 6 passengers. It has no passenger yet.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-06 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add the passengers `Test One` and `Test Two` with **Add Passenger**. | The count reads `2 passengers`. |
| 2 | Press **Autofill**. | The dialog **Autofill Passengers** shows **Number of Passengers** `4`, the group size less the passengers already there. |
| 3 | Press **Create Passengers** (`#btnConfirmAutofill`). | The notice `Created 4 placeholder passenger(s)` shows. Rows 3 to 6 read `Passenger 3` to `Passenger 6`. The count reads `6 passengers`. |
| 4 | Open `Passenger 5`, set **First Name** `Five` and **Last Name** `Edited`, and press **Save**. Reload the page. | Row 5 reads `Five Edited`. The other placeholders keep their names. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAutofillModal` and `confirmAutofill` in `tqweb-adm/js/modules/groups-passengers.js`.

---

## TC-12-07 Autofill makes no placeholder when the group is full, negative

**Verifies** REQ-PAX-002: the system prevents Autofill when the group already has as many passengers as its size.

**Test objects.** TO-12

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, for 6 passengers, and filled it with six passengers with SP-06.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-07 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Autofill**. | The page says that the group is already full, and offers no placeholder to create. |
| 2 | If a dialog opened anyway, press **Create Passengers**. | No passenger is added. The count still reads `6 passengers`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `openAutofillModal` in `tqweb-adm/js/modules/groups-passengers.js` proposes at least 1, and `confirmAutofill` does not compare with the group size.

---

## TC-12-08 A passenger is deleted after a confirmation

**Verifies** REQ-PAX-005: the user deletes a passenger after confirming, and the passenger leaves the count.

**Test objects.** TO-12, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and filled it with six passengers with SP-06.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-08 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the bin **Delete** of `Passenger 6`. | The dialog **Delete Passenger** asks `Are you sure you want to delete passenger "Passenger 6"?`, with **Cancel** and **Delete**. |
| 2 | Press **Cancel**. | The dialog closes. `Passenger 6` is still there, and the count reads `6 passengers`. |
| 3 | Press the bin of `Passenger 6` again, then **Delete**. | The notice `Passenger deleted successfully` shows. `Passenger 6` is gone, and the count reads `5 passengers`. |
| 4 | Open `Passenger 5` with the pencil **Edit**, press **Delete** in the dialog, then **Delete** in the confirmation. | The notice `Passenger deleted successfully` shows, and the count reads `4 passengers`. |
| 5 | Reload the page. | Four passengers remain. Neither `Passenger 5` nor `Passenger 6` is listed. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `confirmDelete`, `deletePax` and `doDeletePax` in `tqweb-adm/js/modules/groups-passengers.js` call `groups/pax/delete`, which `GroupApi` does not have and `config/api-roles.properties` does not list.

---

## TC-12-09 Deleting a passenger who has a room warns first and frees the bed

**Verifies** REQ-PAX-005 and REQ-VAL-004: the system warns when the passenger is assigned to a room, and removes the passenger from the room on deletion.

**Test objects.** TO-12, TO-14

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06, SP-07

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, filled it with six passengers with SP-06, and gave it a hotel booking with three rooms of two passengers with SP-07.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-09 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the bin **Delete** of `Passenger 6`. | The confirmation also says that `Passenger 6` is in a room of `TQA Hotel Marina`, and that the room loses the passenger. |
| 2 | Press **Delete**. | The notice `Passenger deleted successfully` shows, and the count reads `5 passengers`. |
| 3 | Go to **Accommodation**, and open the **Rooming List** of `TQA Hotel Marina`. | The room that held `Passenger 6` now holds one passenger. `Passenger 6` is listed nowhere. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `confirmDelete` in `tqweb-adm/js/modules/groups-passengers.js` asks the same question whatever the rooms. The delete endpoint is missing (TC-12-08).

---

## TC-12-10 The import template downloads with its headings and examples

**Verifies** the Excel template of the passengers (`inbound-operations.md`; TO-12). The template shows which columns the import reads.

**Test objects.** TO-12

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-10 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Download Template** (`#btnDownloadTemplate`). | The notice `Template downloaded successfully` shows, and the browser saves `passenger_import_template.xlsx`. No error notice shows. Attach the file. |
| 2 | Open the file. | One sheet, `Passengers`. Row 1 holds 15 headings, from `First Name*`, `Last Name*`, `Gender (M/F)`, `Date of Birth (yyyy-MM-dd)` to `Emergency Contact`, `Emergency Tel`, `Visa Required` and `Visa Status`. |
| 3 | Look at rows 2 and 3. | They hold the examples `John Doe` and `Jane Smith`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `downloadTemplate` in `tqweb-adm/js/modules/groups-passengers.js` calls `fetch` with no `Authorization` header, which CLAUDE.md says must come from `getAuthHeaders()`. `PaxExcelService.generateTemplate` in `tqapp`. The endpoint `groups/pax/template`.

---

## TC-12-11 Passengers are imported from an Excel file

**Verifies** the Excel import of passengers (TO-12): each good row of the file becomes a passenger of the group, and the result is reported.

**Test objects.** TO-12

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no passenger yet.
2. The tester has file A of this book.
3. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-11 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Import from Excel** (`#btnUploadPax`) and choose `tqa-pax-a.xlsx`. | The dialog **Import Results** opens: **Total Processed** `3`, **Inserted** `3`, **Updated** `0`, **Failed** `0`. No list of errors shows. |
| 2 | Press **Close** and look at the table. | Three rows: `Ann Importone`, `Ben Importtwo` and `Cara Importthree`, with the genders, nationalities, passports and phones of file A. The count reads `3 passengers`. |
| 3 | Open `Ann Importone`. | The dialog shows the date of birth `1980-04-10`, **Passport Expiry** `2031-04-09`, **Email** `ann.importone@example.com`, **Age** `46` and **Notes** `Vegetarian`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `handleExcelUpload` and `showImportResults` in `tqweb-adm/js/modules/groups-passengers.js`. `PaxExcelService.parseExcelFile` and `importPassengers` in `tqapp`. The endpoint `groups/pax/import`.

---

## TC-12-12 A second import updates the passengers it recognises and adds the others

**Verifies** the import's handling of passengers already in the group: a row with the same last name and passport number updates that passenger instead of adding a second one.

**Test objects.** TO-12

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no passenger yet.
2. The tester has the files A and B of this book.
3. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-12 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Import `tqa-pax-a.xlsx` with **Import from Excel**, and press **Close**. | **Inserted** `3`. The count reads `3 passengers`. |
| 2 | Import `tqa-pax-b.xlsx`. | **Total Processed** `4`, **Inserted** `1`, **Updated** `3`, **Failed** `0`. |
| 3 | Press **Close** and look at the table. | Four rows. `Ann Importone`, `Cara Importthree` and one `Ben Importtwo` with the passport `TQA000102` are listed once each. That `Ben Importtwo` now has the phone `+971500000222`. A second `Ben Importtwo` has the passport `TQA000199`. The count reads `4 passengers`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `PaxExcelService.findDuplicate` matches on the last name and the passport number, ignoring case and spaces at the ends. `mergeIntoExisting` copies the fields that the file fills.

---

## TC-12-13 The import refuses rows without a name and warns about faulty fields, negative

**Verifies** the report of row errors of the Excel import (TO-12) and REQ-VAL-003, with the owner's decision of 2026-12-12: a row without a required name is refused and reported as an error. A row with a gender other than M or F, or a date in another form, is imported without that field and reported as a warning. Each report names the row and the field.

**Test objects.** TO-12

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no passenger yet.
2. The tester has file C of this book.
3. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-13 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Import `tqa-pax-c.xlsx` with **Import from Excel**. | **Total Processed** `4`, **Inserted** `3`, **Updated** `0`, **Failed** `1`. Inserted, Updated and Failed add up to Total Processed. |
| 2 | Look at the errors. | One error: row `3`, the first name, `First name is required`. |
| 3 | Look at the warnings. | Two warnings, shown apart from the errors: row `4`, the gender, `Gender must be 'M' or 'F'`, and row `5`, the date of birth, `Invalid date format. Use yyyy-MM-dd`. Each says that the row was imported without that field. |
| 4 | Press **Close** and look at the table. | Three passengers: `Dan Importfour`, `Eve Importsix` with no gender, and `Fay Importseven` with no date of birth. The count reads `3 passengers`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `PaxExcelService.parseRow` stops a row only for a missing name. For a wrong gender or date it records an error and still returns the row, which `importPassengers` then saves, as intended. But `importPaxFromExcel` in `GroupApi` counts those errors in Total Processed and Failed on top of the saved rows, and `showImportResults` lists them all as errors: there is no kind "warning".

---

## TC-12-14 The import refuses a file that is not Excel, or too long, negative

**Verifies** the limits of the Excel import (TO-12): only `.xlsx` and `.xls` files, and at most 500 rows.

**Test objects.** TO-12

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no passenger yet.
2. The tester has the files D and E of this book.
3. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-14 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Import from Excel**. In the file dialog, show all files, and choose `tqa-pax-d.csv`. | The error notice `Please select an Excel file (.xlsx or .xls)` shows. No dialog **Import Results** opens. |
| 2 | Press **Import from Excel** and choose `tqa-pax-e.xlsx`. | The error notice `Failed to import passengers: Excel file exceeds maximum of 500 rows` shows. |
| 3 | Look at the table. | It shows `No Passengers`. No row of file E was imported. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `handleExcelUpload` in `tqweb-adm/js/modules/groups-passengers.js`. `PaxExcelService.parseExcelFile`, the limit `MAX_IMPORT_ROWS`.

---

## TC-12-15 Passport numbers are encrypted in the database

**Verifies** REQ-NFR-005: passport numbers of passengers are encrypted at rest.

**Test objects.** TO-12

**Priority.** High

**Uses.** GRP-AGENT, TQA-ALPHA, SP-02, SP-05, SP-11

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. A person with read-only access to the tenant databases of the environment takes part in step 3.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-15 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of **Group Passengers**. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open **Group Passengers** of {group_name} and read the address. | Write down the number after `groupId=` as {group_id}. |
| 2 | Add the passenger `Test Crypto` with **Passport Number** `TQA000501`. | The row shows `TQA000501`. |
| 3 | Run SP-11 for the tenant `tqa-alpha` and the group {group_id}. | The row of `Test Crypto` has a `passportnum` that is not `TQA000501` and does not contain it. |
| 4 | Reload **Group Passengers**. | The row still shows `TQA000501`: the page reads it back decrypted. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `TrippaxEntity` in `tqapp` maps `passportnum` as a plain column of up to 50 characters, with no converter.

---

## TC-12-16 Closing the passenger dialog with unsaved changes warns first

**Verifies** REQ-UX-001: the page warns before changes are lost, with the choices Save and Continue, Discard and Continue, and Cancel.

**Test objects.** TO-12, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-06

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and filled it with six passengers with SP-06.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-16 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open `Passenger 4`, set **First Name** to `Changed`, and press **Cancel**. | A warning asks what to do with the unsaved change, offering Save and Continue, Discard and Continue, and Cancel. |
| 2 | Choose Cancel. | The dialog stays open with `Changed`. |
| 3 | Press **Cancel** again and choose Discard and Continue. | The dialog closes. Row 4 still reads `Passenger 4`. |
| 4 | Open `Passenger 4`, set **First Name** to `Changed`, and press **Back to Summary** behind the dialog, or close the browser tab. | The same warning, or the browser's own question about leaving the page, shows before the change is lost. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** No groups page tracks unsaved changes (see TC-10-16).

---

## TC-12-17 Text that looks like markup shows as text in the list

**Verifies** the rule of the admin portal that text entered by a user is shown as text (CLAUDE.md: `escapeHtml()` before inserting user data). It guards the list, the dialogs and the confirmation of deletion.

**Test objects.** TO-12, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-17 <date of the run>`. |
| `marked_name` | literal | `<b>Bold</b>` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Add a passenger with **First Name** {marked_name}, **Last Name** `Markup` and **Nationality** {marked_name}. | The row reads `<b>Bold</b> Markup` with the angle brackets as text, and the nationality reads `<b>Bold</b>`. Nothing is bold. |
| 2 | Press the bin **Delete** of that row. | The confirmation asks about `"<b>Bold</b> Markup"` with the angle brackets as text. Press **Cancel**. |
| 3 | Press **Back to Summary**. | Nothing on the summary is bold or broken. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `renderPaxTable` in `tqweb-adm/js/modules/groups-passengers.js` escapes each value. `TQ.confirm` in `tqpro-components.js` escapes its message.

---

## TC-12-18 The page shows and keeps the emergency contact and visa details of a passenger

**Verifies** the owner's decision of 2026-12-12: the inbound page shows the fields that the template imports, the emergency contact, the emergency telephone, whether a visa is required and the visa status, and lets the user edit them.

**Test objects.** TO-12

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05. It has no passenger yet.
2. The tester has file A of this book.
3. The tester is signed in as `GRP-AGENT`, on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-12-18 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Import `tqa-pax-a.xlsx` with **Import from Excel**, and press **Close**. | **Inserted** `3`. |
| 2 | Open `Ann Importone`. | The dialog shows the fields Emergency Contact `Hans Importone`, Emergency Tel `+491700000101`, Visa Required `YES` and Visa Status `APPROVED`. |
| 3 | Open `Ben Importtwo`. Fill in Emergency Contact `Test Contact`, Emergency Tel `+971500000909`, Visa Required `NO`, and press **Save**. Reload the page and open `Ben Importtwo` again. | The three values are kept. |
| 4 | Open `Ann Importone`, change only **Phone** to `+971500000111`, and press **Save**. Reload and open her again. | Her emergency contact and visa details are unchanged. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `CTripPax` and the mapping `TripPax` store `emergencyContact`, `emergencyTel`, `visaRequired` and `visaStatus`, and `TripPax` in `groups-core.js` carries them, but the dialog of `groups-passengers.html` has no field for them. The outbound page `outbound-groups-passengers.html` shows them.
