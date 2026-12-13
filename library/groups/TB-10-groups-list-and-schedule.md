# TB-10 The inbound groups list and the schedule

This book is for the tester who checks the page **Incoming Groups** (`groups-list.html`) of the admin portal: making and editing a group, its status, the filter, the partner lookup, and the schedule of coming events with its print and Excel download. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first.

The summary page of a group is in TB-11. The refusals of roles and of the other tenant are in TB-18.

## What the page shows

1. An action bar: **New Group** (`#btnCreateGroup`), **Filter** (`#btnFilter`), **Print Schedule** (`#btnPrintSchedule`), **Download Schedule** (`#btnDownloadSchedule`) and the selector **Range** (`#scheduleRange`).
2. A strip of group cards. Each card shows the name, a status badge, the partner, the arrival and departure dates (YYYY-MM-DD), the passengers (`6 pax`), the nights (`4N`), three readiness icons (hotels, transport, activities) and the buttons **Edit** and **Manage**.
3. The table **Group Schedule**, with the columns Group, Event, Date / Time and Status, and a grey row for each date.

By default the list shows the groups that arrive from today to six months from today, and hides the groups that have departed.

The status badges have these colours: In Preparation grey, Quote Sent light blue, Confirmed green, Cancelled red, Arrived blue, Departed black.

---

## TC-10-01 An agent makes a new group, and its summary opens

**Verifies** REQ-GRP-001. A group is made with its essential information and starts IN PREPARATION.

**Test objects.** TO-10, TO-04

**Priority.** High

**Uses.** GRP-AGENT, SP-02

**Preconditions.**

1. The tester is signed in as `GRP-AGENT` with SP-02.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-01 <date of the run>`, such as `QA TC-10-01 2026-12-08`. |
| `arrival` | new | The date 14 days after the run. |
| `departure` | new | The date 18 days after the run. |
| `quote_by` | new | The date 3 days after the run. |
| `confirm_by` | new | The date 7 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open **Inbound Groups** under **Groups** in the side menu. | The page **Incoming Groups** opens. The selector **Range** shows **1 Month**. |
| 2 | Press **New Group** (`#btnCreateGroup`). | The dialog **New Group** opens with empty fields. **Status** shows **In Preparation**, and the line under the fields reads `Rates will be fetched on save`. |
| 3 | In **Partner Agency**, type `TQA Partner Al` and pick `TQA Partner Alpha Tours` from the list. | The field takes the name, and its border turns green. |
| 4 | Fill in **Group Name** {group_name}, **Arrival Date/Time** {arrival} at 10:00, **Departure Date/Time** {departure} at 18:00, **Passengers** `6`, **Nights** `4`, **Quote By** {quote_by}, **Confirm By** {confirm_by}, **Group Leader** `Test Leader One`, **Partner Contact** `Test Contact One` and **Currency** `AED`. | The fields hold the values. |
| 5 | Press **Save Group** (`#btnSaveGroup`). | The notice `Group created successfully` shows, and the page **Group Summary** of {group_name} opens. |
| 6 | Open **Inbound Groups** again. | The card of {group_name} shows the badge `IN PREPARATION` in grey, `TQA Partner Alpha Tours`, the dates {arrival} – {departure}, `6 pax` and `4N`. Its three readiness icons are grey. |
| 7 | Press **Edit** on the card. | The dialog **Edit Group** shows every value of step 4. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`, functions `saveGroup` and `editInfo`. The endpoint `groups/group/write`.

---

## TC-10-02 The group dialog refuses a group without a name, a known partner or dates, negative

**Verifies** REQ-VAL-003. A group needs a name, a partner agency from the master data, an arrival and a departure.

**Test objects.** TO-10, TO-04

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02

**Preconditions.**

1. The tester is signed in as `GRP-AGENT` with SP-02, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-02 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **New Group**. Pick `TQA Partner Alpha Tours` in **Partner Agency**, fill in **Arrival Date/Time** {arrival} at 10:00 and **Departure Date/Time** {departure} at 18:00, and leave **Group Name** empty. Press **Save Group**. | The notice `Please fill in all required fields` shows. The dialog stays open. |
| 2 | Fill in **Group Name** {group_name}. Replace the partner with the text `TQA Partner Nobody`, which is not in the list. | The field **Partner Agency** turns yellow with an amber border. |
| 3 | Press **Save Group**. | The notice `Please select a partner from the lookup list` shows. The dialog stays open. |
| 4 | Pick `TQA Partner Alpha Tours` again, and clear **Departure Date/Time**. Press **Save Group**. | The notice `Arrival and departure dates are required` shows. The dialog stays open. |
| 5 | Press **Cancel**, and look at the card strip. | No card named {group_name} exists. |

**Postconditions.** Nothing has changed.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`, function `saveGroup`.

---

## TC-10-03 A new group must arrive in the future and depart after it arrives, negative

**Verifies** REQ-VAL-001 and REQ-GRP-001. A departure that is not after the arrival is refused. A new group cannot arrive in the past.

**Test objects.** TO-10

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02

**Preconditions.**

1. The tester is signed in as `GRP-AGENT` with SP-02, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-03 <date of the run>`. |
| `yesterday` | new | The date before the day of the run. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **New Group**. Pick `TQA Partner Alpha Tours`, fill in **Group Name** {group_name}, **Arrival Date/Time** {yesterday} at 10:00 and **Departure Date/Time** {arrival} at 18:00. Press **Save Group**. | The notice `Arrival date must be in the future` shows, and the cursor is in **Arrival Date/Time**. |
| 2 | Set **Arrival Date/Time** to {arrival} at 10:00 and **Departure Date/Time** to the same date and time. Press **Save Group**. | The notice `Departure date must be after the arrival date` shows, and the cursor is in **Departure Date/Time**. |
| 3 | Set **Departure Date/Time** to {yesterday} at 18:00. Press **Save Group**. | The same notice shows. |
| 4 | Press **Cancel**, and look at the card strip. | No card named {group_name} exists. |

**Postconditions.** Nothing has changed.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`, function `saveGroup`.

---

## TC-10-04 An agent edits a group from its card, and the change is kept

**Verifies** REQ-GRP-003. Every field of a group can be changed after it is made.

**Test objects.** TO-10

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-04 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `new_name` | new | `QA TC-10-04 <date of the run> edited`. |
| `new_departure` | new | The date 19 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Edit** on the card of {group_name}. | The dialog **Edit Group** opens with the values of the group. **Partner Agency** shows `TQA Partner Alpha Tours` with a green border. |
| 2 | Change **Group Name** to {new_name}, **Partner Agency** to `TQA Partner Beta Travel`, **Departure Date/Time** to {new_departure} at 12:00, **Passengers** to `8`, **Nights** to `5`, **Group Leader** to `Test Leader Two` and **Currency** to `USD`. Press **Save Group**. | The notice `Group updated successfully` shows. The dialog closes and the page stays on **Incoming Groups**. |
| 3 | Look at the card of {new_name}. | It shows `TQA Partner Beta Travel`, the new departure date, `8 pax` and `5N`. |
| 4 | Reload the page. | The card still shows the values of step 3. |
| 5 | Press **Edit** on the card. | The dialog shows every value of step 2, with the departure at 12:00. |

**Postconditions.**

1. The status of {new_name} is set to Cancelled.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`, functions `editInfo` and `saveGroup`. The endpoint `groups/group/write`.

---

## TC-10-05 The status of a group moves through its whole lifecycle

**Verifies** REQ-GRP-004. A group takes the statuses IN PREPARATION, QUOTE SENT, CONFIRMED, ARRIVED, DEPARTED and CANCELLED, chosen from a list, and shows the current one prominently.

**Test objects.** TO-10

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-05 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the card of {group_name}. | The badge reads `IN PREPARATION`, in grey. |
| 2 | With **Edit**, set **Status** to **Quote Sent** and save. | The badge reads `QUOTE SENT`, in light blue. |
| 3 | Set **Status** to **Confirmed** and save. | The badge reads `CONFIRMED`, in green. |
| 4 | Set **Status** to **Arrived** and save. | The badge reads `ARRIVED`, in blue. |
| 5 | Set **Status** to **Departed** and save. | The badge reads `DEPARTED`, in black. The card stays on the list, because the departure date has not passed. |
| 6 | Set **Status** to **Cancelled** and save. | The badge reads `CANCELLED`, in red. |
| 7 | Reload the page. | The badge still reads `CANCELLED`. |

**Postconditions.** None.

**Source evidence.** `tqweb-adm/groups-list.html`, the select `#groupStatus`. `GroupUtils.getStatusBadgeClass` in `tqweb-adm/js/modules/groups-core.js`.

---

## TC-10-06 One agent edits a group that another agent made

**Verifies** REQ-NFR-004, as replaced by the owner's decision of 7 December 2026: any agent may edit any group of the tenant.

**Test objects.** TO-10, TO-01

**Priority.** High

**Uses.** GRP-AGENT, GRP-AGENT-2, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. `GRP-AGENT` and `GRP-AGENT-2` are each signed in with SP-02, in a private window of their own, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-06 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT-2`, look at the card strip. | The card of {group_name} is there. |
| 2 | As `GRP-AGENT-2`, press **Edit** on it, set **Group Leader** to `Leader Set By Agent Two` and **Status** to **Quote Sent**, and press **Save Group**. | The notice `Group updated successfully` shows. The badge reads `QUOTE SENT`. |
| 3 | As `GRP-AGENT`, reload the page and press **Edit** on the card of {group_name}. | **Group Leader** reads `Leader Set By Agent Two` and **Status** reads **Quote Sent**. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled.

**Source evidence.** `GroupApi.write` and `GroupManagerFacade`, which check no owner of a group. `config/api-roles.properties`, `groups/group/write=agent,admin`.

---

## TC-10-07 The filter finds groups by partner, by arrival dates and by status

**Verifies** REQ-GRP-002. Groups are found by a range of arrival dates and by partner agency, alone or together, and by status.

**Test objects.** TO-10, TO-04

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made three groups with SP-05 and then changed them with **Edit**:

   | Group | Partner | Arrival | Status |
   |---|---|---|---|
   | {group_a} | `TQA Partner Alpha Tours` | {arrival_a} | In Preparation |
   | {group_b} | `TQA Partner Beta Travel` | {arrival_b} | Confirmed |
   | {group_c} | `TQA Partner Alpha Tours` | {arrival_c} | Quote Sent |

2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_a` | new | `QA TC-10-07 A <date of the run>`. |
| `group_b` | new | `QA TC-10-07 B <date of the run>`. |
| `group_c` | new | `QA TC-10-07 C <date of the run>`. |
| `arrival_a` | new | The date 14 days after the run. |
| `arrival_b` | new | The date 40 days after the run. |
| `arrival_c` | new | The date 100 days after the run. |
| `range_from` | new | The date 30 days after the run. |
| `range_to` | new | The date 60 days after the run. |

**Steps.**

Each expected result speaks only of the three groups of this case. Groups of other cases and runs may show as well.

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the card strip. | {group_a}, {group_b} and {group_c} all show. |
| 2 | Press **Filter**. In **Partner Agency** type `TQA Partner Be`, pick `TQA Partner Beta Travel`, and press **Apply**. | Only {group_b} shows. |
| 3 | Press **Filter**, then **Reset**. | All three show again. |
| 4 | Press **Filter**. Set **Arrival From** to {range_from} and **Arrival To** to {range_to}, and press **Apply**. | Only {group_b} shows. |
| 5 | Press **Filter**, then **Reset**. Then press **Filter**, set **Status** to **Quote Sent**, and press **Apply**. | Only {group_c} shows. |
| 6 | Press **Filter**, then **Reset**. Then press **Filter**, pick `TQA Partner Alpha Tours` and set **Status** to **In Preparation**, and press **Apply**. | Only {group_a} shows. |
| 7 | Press **Filter**, then **Reset**. | All three show again. **Arrival From** is today and **Arrival To** is six months from today. |

**Postconditions.**

1. The status of {group_a}, {group_b} and {group_c} is set to Cancelled.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`, functions `loadGroups`, `applyFilter` and `resetFilters`. The endpoint `groups/group/list`, which filters by partner and arrival. The status filter is applied in the page.

---

## TC-10-08 A filter that finds nothing says so

**Verifies** REQ-GRP-002. Empty search results are handled gracefully.

**Test objects.** TO-10, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02

**Preconditions.**

1. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `far_from` | new | The date three years after the run. |
| `far_to` | new | The day after {far_from}. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Filter**. Set **Arrival From** to {far_from} and **Arrival To** to {far_to}, and press **Apply**. | The card strip and the schedule are gone. The page shows `No Groups Found` and `Try adjusting your filters or create a new group.`, with a button **New Group**. No error notice shows. |
| 2 | Press the **New Group** button under the message. | The dialog **New Group** opens. |
| 3 | Press **Cancel**, then **Filter** and **Reset**. | The cards and the schedule show again. |

**Postconditions.** Nothing has changed.

**Source evidence.** `tqweb-adm/groups-list.html`, the block `#emptyState`.

---

## TC-10-09 A group that has arrived and not yet departed stays on the default list

**Verifies** REQ-GRP-002 and REQ-GRP-004. The page hides only the groups that have departed. A group that is in the country is the one the operations staff need most.

The default filter of the page starts at today's arrivals, while the page itself hides only departed groups. This case checks that a group in progress is not lost between the two rules.

**Test objects.** TO-10, TO-11

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-09 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `yesterday` | new | The date before the day of the run. |
| `in_three_days` | new | The date 3 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Edit** on the card of {group_name}. Set **Arrival Date/Time** to {yesterday} at 10:00, **Departure Date/Time** to {in_three_days} at 18:00 and **Status** to **Arrived**. Press **Save Group**. | The notice `Group updated successfully` shows. An existing group may be given an arrival in the past. |
| 2 | Reload the page. | The card of {group_name} shows, with the badge `ARRIVED`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`: `setDefaultFilters` sets **Arrival From** to today, and `loadGroups` hides groups whose departure is before today. `GroupApi.listGroups` calls `getArrivals`, which filters by arrival only.

---

## TC-10-10 The partner lookup offers the partners of the tenant and marks the choice

**Verifies** REQ-UX-002 and REQ-INT-002. The partner field searches the master data by part of the name and shows whether the text matches a partner.

**Test objects.** TO-10, TO-04

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02

**Preconditions.**

1. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **New Group** and type `TQA Partner` in **Partner Agency**. Wait one second. | The list under the field offers `TQA Partner Alpha Tours` and `TQA Partner Beta Travel`. |
| 2 | Go on typing until the field reads `TQA Partner Beta`. | The list offers only `TQA Partner Beta Travel`. The field is yellow with an amber border, because the text is not yet a whole name. |
| 3 | Pick `TQA Partner Beta Travel`. | The field is white with a green border. |
| 4 | Delete the last letter. | The field turns yellow with an amber border again. |
| 5 | Clear the field. | The field has no colour of its own. |
| 6 | Type `partner alpha` in small letters. | The list offers `TQA Partner Alpha Tours`. The search ignores case and matches inside the name. |
| 7 | Press **Cancel**. | The dialog closes. |

**Postconditions.** Nothing has changed.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`, functions `onPartnerInput` and `onPartnerInputCheck`. `CustomerApi.getCompanyLookupImpl`, which searches companies by `ilike`.

---

## TC-10-11 The dashboard tile New Inbound Group opens the dialog for a new group

**Verifies** REQ-GRP-001. A group can be started from the dashboard.

**Test objects.** TO-10

**Priority.** Low

**Uses.** GRP-AGENT, SP-02

**Preconditions.**

1. The tester is signed in as `GRP-AGENT`, on the dashboard (`index.html`).

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press the tile **New Inbound Group**. | **Incoming Groups** opens, and the dialog **New Group** opens over it within a second. |
| 2 | Press **Cancel**. | The dialog closes, and the list shows. |

**Postconditions.** Nothing has changed.

**Source evidence.** `tqweb-adm/index.html`, the link `groups-list.html?action=new`. `applyUrlParams` in `tqweb-adm/js/modules/groups-list.js`.

---

## TC-10-12 The schedule lists the events of a group by date, with their readiness

**Verifies** REQ-GRP-005 and the schedule of `implementation.md`, section 5.3. The schedule shows the hotel check-ins and check-outs, transports and activities of the coming days, each with signals of what is not yet ready.

**Test objects.** TO-11

**Priority.** High

**Uses.** GRP-AGENT, SP-02, SP-05, SP-09

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}.
2. `GRP-AGENT` gave it one event of each kind with SP-09: a confirmed booking of `TQA Hotel Marina` with a confirmation number, the transport `Airport pickup` without a driver, and the activity `TQA Desert Safari` on {day_two} that needs tickets.
3. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**, with the range **1 Month**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-12 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Find the grey date row of {arrival} in **Group Schedule**. | Under it, in the order of time, are two rows of {group_name}: `Airport pickup` at 10:30 and `Check-in: TQA Hotel Marina` at 14:00. |
| 2 | Look at the Status of the row `Airport pickup`. | Three yellow signals: `Unconfirmed`, `No driver` and `No phone`. No red `Not booked`, because the transport has a supplier. |
| 3 | Look at the Status of the row of the check-in. | One green signal, `Confirmed`. No `No confirmation`, because the booking has a confirmation number. |
| 4 | Find the date row of {day_two}. | It holds `TQA Desert Safari` at 15:00, with one yellow `Tickets needed`. |
| 5 | Find the date row of {departure}. | It holds `Check-out: TQA Hotel Marina` at 11:00, with the same signal as the check-in. |
| 6 | Look at the readiness icons on the card of {group_name}. | The hotel icon is green, and the transport and activity icons are amber. |
| 7 | On **Group Transportation**, give the transport the **Driver** `Test Driver`, the **Driver Phone** `+971500000001`, and turn **Confirmed** on. Save, and go back to **Incoming Groups**. | The row `Airport pickup` shows one green `Confirmed`, and the card's transport icon is green. |
| 8 | On **Group Activities**, open `TQA Desert Safari`, turn **Transfer Included** on and press **Save Activity**. Go back to **Incoming Groups**. | On {day_two}, the row `TQA Desert Safari` adds a light blue `Transfer incl.`. A new row `Transfer: TQA Desert Safari` at 15:00 shows a red `Not booked` and a yellow `Unconfirmed`, `No driver` and `No phone`. The card's transport icon is amber again. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled.

**Source evidence.** `buildScheduleEvents`, `buildHotelAlerts`, `buildTransportAlerts` and `buildActivityAlerts` in `tqweb-adm/js/modules/groups-core.js`. `updateCardPrepIcons` in `tqweb-adm/js/modules/groups-list.js`. `GroupManagerFacade.autoCreateTransferForActivity`, called by the endpoint `groups/tripservice/write`.

---

## TC-10-13 The range selector limits the schedule to the chosen period

**Verifies** the schedule of `implementation.md`, section 5.3: the range of 2 weeks, 1 month, 2 months or 3 months.

**Test objects.** TO-11

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, then changed it with **Edit** to arrive on {arrival} at 10:00 and depart on {departure} at 18:00.
2. On **Group Activities**, the group has the activity `TQA City Tour` at {day_45} 09:00, and the activity `TQA Desert Safari` at {day_80} 15:00.
3. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-13 <date of the run>`. |
| `arrival` | new | The date 20 days after the run. |
| `departure` | new | The date 85 days after the run. |
| `day_45` | new | The date 45 days after the run. |
| `day_80` | new | The date 80 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Set **Range** to **2 Weeks**. | The label beside the title reads `Next 2 weeks`. No event of {group_name} shows. |
| 2 | Set **Range** to **1 Month**. | The label reads `Next 1 month`. Of {group_name}, only events on {arrival} show. |
| 3 | Set **Range** to **2 Months**. | The label reads `Next 2 months`. `TQA City Tour` on {day_45} shows as well. |
| 4 | Set **Range** to **3 Months**. | The label reads `Next 3 months`. `TQA Desert Safari` on {day_80} shows as well. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled.

**Source evidence.** `onScheduleRangeChange` and `renderScheduleTable` in `tqweb-adm/js/modules/groups-list.js`.

---

## TC-10-14 Print Schedule prints only the schedule

**Verifies** the schedule print of `implementation.md`, section 5.3: a portrait page with the schedule table and a print header, without the action bar and the cards.

**Test objects.** TO-11

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-09

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it its events with SP-09, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**, with the range **1 Month**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-14 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Print Schedule**. | The browser's print preview opens in portrait. |
| 2 | Look at the preview. | It starts with the heading `Incoming Groups Schedule` and the dates of the range. It shows the schedule table with its date rows and signals. It shows no side menu, no action bar, no card strip and no dialog. |
| 3 | Look at the number of pages. | No page of the preview is blank. |
| 4 | Save the preview as a PDF, and close it. | The file holds what the preview showed, including the four events of {group_name}. Attach it as evidence. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled.

**Source evidence.** `tqweb-adm/groups-list.html`, the classes `d-print-none` and `d-print-block`. The TQ-55 fix of an empty second page.

---

## TC-10-15 Download Schedule gives an Excel file with the same events and signals

**Verifies** the Excel download of `implementation.md`, section 4.11: the schedule of the listed groups in the chosen range, as a file.

**Test objects.** TO-11

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-09

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival} and departing on {departure}, and gave it its events with SP-09, with the activity on {day_two}.
2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**, with the range **1 Month**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-15 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |
| `day_two` | new | The date 15 days after the run. |
| `departure` | new | The date 18 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Download Schedule**. | The button reads `Exporting...` for a moment. The browser saves the file `group_schedule.xlsx`. No error notice shows. |
| 2 | Open the file. | It has one sheet, `Group Schedule`, with the title `Incoming Groups Schedule` and the columns `Group`, `Event Type`, `Event Description`, `Date / Time` and `Status`. |
| 3 | Find the rows of {group_name}. | They are the events that the page shows for it in the same range: `Transport` `Airport pickup`, `Check-in` and `Check-out` `TQA Hotel Marina`, and `Activity` `TQA Desert Safari`, with the same dates and times. There is no row `Transfer: TQA Desert Safari`, because SP-09 leaves the transfer off. |
| 4 | Compare the column `Status` with the signals on the page. | The transport reads `No driver, No phone`. The activity reads `Tickets needed`. The hotel rows do not read `No confirmation`, because the booking has a confirmation number. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled.

**Source evidence.** `downloadScheduleExcel` in `tqweb-adm/js/modules/groups-list.js`. `ScheduleExcelService` in `tqapp`, functions `buildHotelSignals`, `buildTransportSignals` and `buildActivitySignals`. The endpoint `groups/exportSchedule`.

---

## TC-10-16 Closing the group dialog with unsaved changes warns first

**Verifies** REQ-UX-001. The page warns before changes are lost, with the choices Save and Continue, Discard and Continue, and Cancel.

**Test objects.** TO-10, TO-03

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05, arriving on {arrival}.
2. The tester is signed in as `GRP-AGENT`, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-10-16 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Press **Edit** on the card of {group_name}, and change **Group Leader** to `Unsaved Leader`. | The field shows the new text. |
| 2 | Press **Cancel**. | A warning asks what to do with the changes, offering to save and continue, to discard and continue, or to stay in the dialog. |
| 3 | Choose to stay in the dialog. | The dialog is still open, and **Group Leader** reads `Unsaved Leader`. |
| 4 | Press **Cancel** again, and choose to discard. | The dialog closes. **Edit** on the card shows the earlier leader, not `Unsaved Leader`. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled.

**Source evidence.** `tqweb-adm/js/modules/groups-list.js`. No code of the groups pages tracks unsaved changes.
