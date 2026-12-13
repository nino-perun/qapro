# Draft notes: wave 1 catalogue (inbound groups)

Status: draft of 2026-12-07, for review by the test lead. The import ignores this file (FMT-005). It sits in `docs/books/`, outside the library folder. Delete it when the review is done and its code gaps are tickets.

## 1. What is here

| File | Content |
|---|---|
| `library/test-objects.md` | The cross-cutting objects TO-01 to TO-04, the inbound-groups objects TO-10 to TO-18, and the priorities |
| `library/shared-procedures.md` | SP-01 to SP-04 make the tenants, the users and the master data once per environment. SP-05 to SP-11 run inside cases. SP-11 needs read access to a tenant database. |
| `library/test-data.md` | The accounts of the collections `platform` (the two tenants, their administrators, the platform administrator) and `groups` (one user per role) |

The conventions book is `library/groups/TB-01-conventions-of-the-groups-books.md`. TB-10 (16 cases), TB-11 (27 cases), TB-12 (18 cases), TB-13 (14 cases), TB-14 (13 cases), TB-15 (16 cases), TB-16 (9 cases) and TB-18 (16 cases) are written: every book of wave 1. SP-09 was added for TB-10, SP-10 for TB-11, SP-11 for TB-12, SP-12 for TB-15, SP-06 and SP-07 were corrected for TB-14, SP-04 gained the offline-ticket stock (step 5) for TB-15, and SP-05 was corrected to the real button names.

On 2026-12-12, SP-09 was changed to leave **Transfer Included** off. Saving an activity with it on adds a transport `Transfer: <activity>` of its own (`autoCreateTransferForActivity`), which TC-10-12 and TC-10-15 did not expect. TC-10-12 now turns it on in a step of its own (step 8) and checks the transport it adds.

## 2. Proposed books of wave 1

The Main books column of the Test Object List uses these keys:

| Book | Pages | Test objects |
|---|---|---|
| TB-01 Conventions of the groups books | | |
| TB-10 The groups list and the schedule | `groups-list` | TO-10, TO-11 |
| TB-11 Group summary, financial summary, quotation and booking | `groups-summary`, `quote` | TO-17, TO-18 |
| TB-12 Passengers | `groups-passengers` | TO-12 |
| TB-13 Accommodation | `groups-accommodation` | TO-13 |
| TB-14 Rooming | `groups-rooming` | TO-14 |
| TB-15 Activities | `groups-activities` | TO-15 |
| TB-16 Transport | `groups-transport` | TO-16 |
| TB-18 Access and tenant isolation in groups | all of them | TO-01, TO-02 |

## 3. Found while drafting

1. **Three delete actions have no endpoint.** The pages call `groups/pax/delete`, `groups/hotel/delete` and `groups/transport/delete` (`tqweb-adm/js/modules/groups-core.js:81`, `:101` and `:138`), and `implementation.md` section 4 lists them. `GroupApi` has no such paths, and `config/api-roles.properties` has no entries for them. Deleting a passenger, a hotel booking or a transport should therefore fail today. The cases for REQ-PAX-005, REQ-ACC-004 and REQ-TXP-003 will fail until it is fixed. Groups themselves have no delete at all, so SP-05 cancels a group instead.
2. **`groupman.html` is legacy too, not only `groupman2.html`.** Section 11.1 of `implementation.md` says both are kept for reference and are not part of the active application, and no page links to `groupman.html`. The plan listed `groupman` as a page under test; this draft gives it no test object.
3. **A manager is refused from groups, but should manage them.** The owner decided on 2026-12-07 that a manager manages groups. TQPro's realm roles are not composite, and every groups endpoint in `config/api-roles.properties` allows only `agent` and `admin`. So a user with only `manager` is refused today. The cases of `GRP-MANAGER` expect access and will fail until `manager` is added to the groups endpoints (and to the lookups they use, such as `customer/companyLookup`).
4. **Any agent edits any group.** The owner decided on 2026-12-07 that there is no ownership of a group. This matches the code: nothing in `GroupApi` checks who made a group. REQ-NFR-004's "users edit their own groups" is superseded. `GRP-AGENT-2` proves it.

## 4. Answered by the owner on 2026-12-07

| Question | Answer | Effect on the draft |
|---|---|---|
| Manager | A manager manages groups. | `GRP-MANAGER` cases expect access (finding 3). |
| Ownership | Any agent edits any group. | `GRP-AGENT-2` proves it (finding 4). |
| Finance | No access to groups yet. Finance gets its own endpoints later. | `GRP-FINANCE` cases expect a refusal. |
| Subsystems | TQPro components, not features. | Default subsystems are `tqpro-api`, `tqpro-app`, `web-adm` and `tq-odoo`, spelled as in YouTrack. |
| CRM | Each tenant may have a CRM of its own. | SP-04 runs for each test tenant. The lookups of `TQA-ALPHA` must not show the master data of `TQA-BETA` (a TO-02 case). |
| Mail on the lab | The current outgoing mail setup is reused. | SP-03 relies on the mail that provisioning configures for each realm. |
| Calendar | Dropped while the page is postponed. | No TB-17. TO-11 covers the schedule only. |

## 5. Still open

1. **The offline tickets of an activity.** Settled for TB-15: SP-04 step 5 keeps a stock of `TQA Aquarium` tickets, and SP-12 assigns them through the API, because no page does (TC-15-12).

## 6. TB-10: cases expected to fail

Read from the code, not yet run. Each will raise a ticket in the pilot unless the owner changes the expected result first.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-10-09 | A group in progress stays on the default list. | The default filter starts at today's arrivals, and the server filters by arrival only, so a group that arrived yesterday disappears. | `setDefaultFilters` in `groups-list.js`, `GroupApi.listGroups` |
| TC-10-12, steps 3 and 5 | A confirmed hotel booking shows a green `Confirmed`. | `buildHotelAlerts` compares with `confirmed` in small letters, while the page stores `CONFIRMED`. The pill shows a blue `CONFIRMED`. | `groups-core.js:1253` |
| TC-10-15, step 1 | The Excel file downloads. | The download sends only `ss_access_token` from session storage, not `getAuthHeaders()`. In OIDC mode the request is likely refused. Its error notice uses the type `danger`, which `showAlert` does not know, so it shows as an info notice. | `downloadScheduleExcel` in `groups-list.js` |
| TC-10-15, step 4 | The hotel rows do not read `No confirmation` when the booking has a number. | The Excel service checks the confirmation date, which the page never sets, so every hotel row reads `No confirmation`. | `ScheduleExcelService.buildHotelSignals` |
| TC-10-16 | Closing a changed dialog warns first (REQ-UX-001). | No groups page tracks unsaved changes. | - |

## 7. TB-10: questions for the test lead

1. **Cancelled groups on the list and the schedule.** Cancelled groups show on the default list and their events on the schedule. Is that intended? It also means that the groups each run cancels stay in the schedule of later runs for weeks. The cases only look at their own groups, so they still work.
2. **Lookup threshold.** REQ-UX-002 says the lookup starts after 2 characters; the code starts after 3. No case checks the threshold yet. Which is right?
3. **Realistic dates.** REQ-VAL-001 asks to refuse dates far in the future (100 years). Nothing checks it. Add a case?
4. **Change log.** REQ-GRP-003 and REQ-GRP-004 ask that changes and status changes be logged with user and time. Nothing on the pages shows it. Leave it out of the books?
5. **Exchange rates.** On save, the browser fetches rates from `open.er-api.com` and stores them on the group. No case checks them, because the lab runners may have no internet access. Add a manual-only case for AWS testing?

## 8. TB-11: cases expected to fail

Read from the code, not yet run.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-11-02, step 4 | A sub-total for accommodation, transport and activities (REQ-FIN-002). | Only the grand total shows. | `groups-summary.html` |
| TC-11-04, step 4 | An excluded total beside the included total (REQ-FIN-004). | Only the included total shows. | `updateTotals` |
| TC-11-09, step 3 | A reload shows another agent's change. | For five minutes after **Manage**, the summary reads the group from a copy in session storage, so the old name and status show. | `getCachedGroup` in `groups-core.js` |
| TC-11-10, step 5 | The quotation shows the group's name, dates and passengers (REQ-QTE-001). | `quote.html` shows only the lines and the total. The PDF has them. | `quote.html` |
| TC-11-10, step 6, and TC-11-15, step 8 | The quotation names the tenant's company. | `quote.html` has `Perun Consultancy Services FZ LLE`, its Dubai address, telephone and mail written into the page, for every tenant. The PDF takes `tqpro.company.*` from `tourlinq.properties`, one value for the whole platform, empty in the repository. Per-tenant settings (`TenantConfig`, `doc/plans/multitenancy.md`) are planned, not built. | `quote.html`, `GroupQuotationPdfRenderer` |
| TC-11-13, step 5 | The PDF leaves out an excluded transport. | When every transport is excluded, the set of included transports is empty, and an empty set is read as "show all". The excluded transport shows in the sections Transport and Schedule, though not in the prices. The same holds for hotels and activities. | `buildTransportSection`, `buildScheduleSection` |
| TC-11-16, steps 3 and 4 | A PDF in USD converts the prices. | The server writes each price as it is, in AED, behind the code `USD`. A quotation of 5,900 AED reads `USD 5,900.00`. A line in another currency is likewise written with the quote's code. | `buildCostRows`, `buildTotalAmount` |
| TC-11-17, step 4 | Opening a quotation keeps another agent's change. | `printQuote` saves the whole group as the page loaded it, to store fresh rates. Another agent's status and leader are set back. | `printQuote` in `groups-summary.js` |
| TC-11-18, step 2 | Text such as `<b>` shows as text in the quotation. | `quote.html` inserts each description without `escapeHtml`. Any agent's description can run script in the browser of whoever opens the quotation. | `quote.html` |
| TC-11-19, step 6, and TC-11-20, step 6 | The Services tab of the booking shows the group's amounts. | The group's lines carry the line total in `sellPrice` and `cost`, with the quantity of rooms or people. `booking-detail.js` multiplies them by the quantity again: the hotel shows Sell `AED 13,500.00`, the safari `AED 6,000.00`, the total `AED 19,900.00`. The Overview, which adds up `sellPrice` alone, shows the right `AED 5,900.00`. | `buildServiceLinesFrom*`, `renderServiceLines` |
| TC-11-19, step 8 | **Agent** shows the agent who made the booking. | The booking's agent is set to the facade's session. With OIDC the page sends an empty session, so the facade uses the configured `system.session`, the identifier of the Odoo system session (section 11), and no agent is recorded. | `buildGroupBookingRequest`, `updateExistingBooking` |
| TC-11-24, steps 1 to 5 | A room's rate counts for each night: the hotel line has Qty 12, not 3. | The summary, the quotation, the PDF and the booking count each room once, whatever the nights. With SP-10's rates of one night, every total of TB-11 that holds the hotel comes out 2700 AED too low in cost and 3375 AED too low in price, so most financial steps of TB-11 fail until this is fixed. | `createFinancialSummary`, `buildServiceLinesFromGroupHotels` |
| TC-11-25, steps 1 to 5 | Cost and price can be changed on the summary (REQ-FIN-003). | The summary shows them as text. | `renderFinancialItems` |
| TC-11-26, steps 1, 3, 4 and 5 | Quotations are kept as numbered versions (REQ-QTE-002). | Nothing stores a quotation. | `printQuote` |
| TC-11-27, steps 3 and 4 | The booking carries the extra costs of the activities. | They are left out, so the booking's cost is 250 AED lower than the summary's. | `buildServiceLinesFromGroupServices` |
| TC-11-22, step 4 | After the booking is cancelled, a new one is made. | `findExistingGroupBooking` finds the cancelled booking and refuses: `A booking already exists for this group (ref: …, status: CANCELLED). Cancel it first or amend manually.` | `GroupManagerFacade` |

## 9. Found while drafting TB-11, outside the groups pages

These belong to the books of bookings (wave 3) and to the developers, not to TB-11.

1. **Booking amounts mean two things.** `recalculateBookingTotals` adds up `sellPrice` as the total of a line. The Services tab, the ERP sales order made at checkout (`createOrUpdateDraftSO`: unit price `sellPrice`, quantity `quantity`) and the cancellation fee (`calculateServiceLineFee`) treat it as a unit price. A booking made from a group therefore sends the ERP a sales order several times too high, and a cancellation fee on the wrong base. A line added by hand with a quantity above 1 makes the opposite error in the booking's total. Critical, `tqpro-app`.
2. **No rate, no warning.** When a group has no stored rates (the browser could not reach `open.er-api.com`), `convertToLocal` returns the amount unchanged. A line in USD is then added to the AED totals as if it were AED, and a quotation in USD shows the AED numbers. Nothing on the page says so. The lab runners may have no internet, so they meet this case. Critical for quotations.
3. **Extra costs stay out of the booking.** Now TC-11-27, after the owner's decision.
4. **The quotation page assumes AED.** `quote.html` adds `(USD)` to the title whenever the currency is not `AED`, and converts with AED as the local currency, whatever the tenant's `local.currency`.

## 10. TB-11: answered by the owner on 2026-12-12

| Question | Answer | Effect on the draft |
|---|---|---|
| Sub-totals and the excluded total (REQ-FIN-002, REQ-FIN-004) | A failure, to be fixed. | TC-11-02, step 4, and TC-11-04, step 4, stay as expected failures. |
| Room prices of inbound groups | Per room per night. Counting them for the whole stay is a failure, to be fixed. | SP-10 types 300 and 375 a night. The hotel line has Qty 12 (rooms times nights). TC-11-24 checks a change of nights. REQ-ROOM-001 already says "per room per night"; the code is what differs. |
| The tenant's company on quotations | Keep the steps now. | TC-11-10, step 6, and TC-11-15, step 8, stay. |
| REQ-FIN-003 and REQ-QTE-002 | Not to be left out. | TC-11-25 and TC-11-26 added. |
| Extra costs in the booking | Carried. | TC-11-27 added. |
| The value in **Agent** of a booking | It is the identifier of the Odoo system session, not a secret (section 11). | TC-11-19, step 8, stays: the fault is that no agent is recorded. |

## 11. The field Agent of a booking

The booking keeps `assignedAgentId`, shown as **Agent** in the list **Bookings**, in the tab **Overview** and in the line under the booking's reference. It should hold the user who handles the booking. A booking made from a group fills it with the session string that `GroupManagerFacade` received. With OIDC sign-in the page sends an empty session, so the facade uses `system.session` from `config/tourlinq-config.xml`.

The owner explained on 2026-12-12 what that value is. It identifies a system session for the Odoo plugin only: it is neither a password nor a token. The plugin looks up the configured Odoo credentials by it, so that all products are visible and quotations and invoices can be made with system privileges, which a user's own Odoo credentials could not do. It works only inside the API. Showing it is therefore no exposure of a secret.

The fault TC-11-19, step 8, records is that a booking made from a group names no agent: **Agent** shows the system session's identifier instead of the user who made the booking.

## 12. TB-12: cases expected to fail

Read from the code, not yet run. SP-06 was corrected on 2026-12-12: Autofill names its placeholders `Passenger 1` to `Passenger 6`, not `Pax 1 Passenger 1`.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-12-01, steps 4 and 5 | Every field of the dialog is kept. | **Title**, **Middle Name**, **Passport Issue Date** and **Lead Passenger** have no field in `CTripPax` and no mapping in `group-entities.xml`. The page shows them until a reload, then they are gone. Data typed by the user is lost without a word. | `CTripPax`, mapping `TripPax` |
| TC-12-02, steps 1 to 5 | The age is calculated from the date of birth (REQ-PAX-001, REQ-PAX-003). | **Age** is typed by hand. A child entered with a date of birth only has the age 0 and is counted as an adult, which changes the child prices of activities. | `groups-passengers.html`, `renderGroupInfoCard` |
| TC-12-05, steps 2 to 4 | DOB and Passport Expiry show the year; Room shows the room; the passenger being edited is highlighted (REQ-PAX-004). | The dates show day and month only (`20.05`). Room reads `pax.roomId`, which the loaded passengers do not have, so it is always `-`. The edit happens in a dialog and no row is marked. | `renderPaxTable` |
| TC-12-07 | Autofill is refused for a full group (REQ-PAX-002). | It proposes 1 and creates it. | `openAutofillModal` |
| TC-12-08, TC-12-09 | A passenger is deleted, with a warning when they have a room (REQ-PAX-005). | `groups/pax/delete` does not exist (section 3, finding 1). The confirmation does not mention rooms. | `doDeletePax`, `confirmDelete` |
| TC-12-10, step 1 | The template downloads. | `downloadTemplate` sends no `Authorization` header. With OIDC the request is refused, and the notice reads `Failed to download template: Failed to download template`. | `downloadTemplate` |
| TC-12-13, steps 1 to 3 | A row without a name is refused as an error; a wrong gender or date is imported without that field, with a warning. | The rows are imported as intended, but the faulty fields are reported as errors, not warnings, and counted twice: Total Processed `6`, Inserted `3`, Failed `3` for four rows. | `GroupApi.importPaxFromExcel`, `showImportResults` |
| TC-12-18, steps 2 to 4 | The inbound page shows and edits the emergency contact and visa details. | The dialog has no such fields, though the import stores them. | `groups-passengers.html` |
| TC-12-15, step 3 | Passport numbers are encrypted at rest (REQ-NFR-005). | `nts.trippax.passportnum` holds the number as typed. | `TrippaxEntity` |
| TC-12-16 | Unsaved changes are warned about (REQ-UX-001). | No groups page tracks them. | - |

## 13. TB-12: found while drafting, and questions

Found:

1. **The booking from a group loses the nationality.** `buildPassengersFromGroupPax` copies `nationalityCode`, which the inbound page never sets; the page stores the free text `nationality`. The booking's passengers have no nationality.
2. **The lead passenger of the booking is always the first.** `buildPassengersFromGroupPax` makes the first passenger the lead. Once the flag **Lead Passenger** is stored (TC-12-01), the booking should take it.
3. **The template carries fields the page does not show.** Emergency contact, emergency telephone, visa required and visa status are imported for inbound groups, but the inbound page shows none of them. Now TC-12-18.
4. **`1 passengers`.** The count does not use the singular. Low; no case.

Answered by the owner on 2026-12-12:

| Question | Answer | Effect on the draft |
|---|---|---|
| A row with a wrong gender or date | Import it, with a warning. | TC-12-13 expects 3 inserted, 1 failed, one error and two warnings. |
| The example rows of the template | They are only examples, to be replaced by the real passengers. | No change to the template. The files of the import cases are made from the template by replacing the examples. |
| Emergency and visa fields on inbound groups | The page should show them. | TC-12-18 added. File A fills them in row 2. |

## 14. TB-13: cases expected to fail

Read from the code, not yet run. SP-07, SP-09 and SP-10 now answer the dialog **Set Up Rooms**, which opens after every new hotel booking.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-13-01, steps 7 and 8; TC-13-08, step 4 | Meal plan, rate type and confirmation number are kept. | `CTripHotel` and the mapping `TripHotel` have no field for them. They show until a reload, then are gone. The confirmation number feeds the schedule's alert `No confirmation` (TB-10), so every booking reads as unconfirmed after a reload. | `CTripHotel`, mapping `TripHotel` |
| TC-13-05 | A check-out on or before the check-in is refused (REQ-ACC-001, REQ-VAL-001). | Neither the page nor `doWriteHotel` compares the dates. Nights shows `0`. | `saveHotel`, `GroupApi.doWriteHotel` |
| TC-13-06 | A warning for dates outside the group's stay (REQ-VAL-001). | No comparison with the group's dates. | `saveHotel` |
| TC-13-07 | Contact, confirmation deadline, room rate, sale rate, and the statuses Open and Quoted (REQ-ACC-001). | The dialog has none of the four fields; they are stored but cannot be entered here. The statuses are Pending, Requested, Confirmed, Cancelled. | `groups-accommodation.html` |
| TC-13-09, step 3 | The booking being edited is highlighted (REQ-ACC-003). | The edit is a dialog; no row is marked. | `renderHotelTable` |
| TC-13-10 | Deleting a booking deletes its rooms (REQ-ACC-004). | `groups/hotel/delete` does not exist. Same gap as the passengers (TC-12-08). | `doDeleteHotel` |
| TC-13-11 | A cancelled booking stays on the summary as a line marked cancelled, and leaves the totals, the quotation and the schedule. | Every booking counts, whatever its status, and nothing marks it. | `createFinancialSummary`, `buildScheduleEvents` |
| TC-13-12 | Badges for Open and Quoted. | The page knows Pending, not Open, and has no Quoted. | `getHotelStatusClass` |
| TC-13-13 | Unsaved changes are warned about (REQ-UX-001). | No groups page tracks them. | - |
| TC-13-14 | The booking's rates are the defaults of its new rooms. | The booking has no rate fields on the page, and Auto-Add proposes `0`. | `openAutoAddModal` |

## 15. TB-13: found while drafting, and questions

Found:

1. **`buildHotelAlerts` compares the status with `confirmed` in lower case.** The page stores `CONFIRMED`, so a confirmed booking gets the info alert `CONFIRMED`, never the success alert `Confirmed`. Low; noted for TB-10's alerts.
2. **The hotel count reads `1 hotels`.** No singular, as with the passengers. Low; no case.
3. **Two places hold a hotel's price.** The booking has `roomRate` and `saleRate`; each room has its own cost and price, which the summary uses (TB-11). The booking's rates are never read. Settled: they are the defaults of new rooms (TC-13-14).

Answered by the owner on 2026-12-12:

| Question | Answer | Effect on the draft |
|---|---|---|
| Statuses of a hotel booking | The page follows REQ-ACC-001: Open, Requested, Quoted, Confirmed, Cancelled. | TC-13-07 expects exactly that list and no Pending; TC-13-12 checks a badge for each. |
| The booking's own rates | They are the defaults of the booking's new rooms. | TC-13-14 added. A later change of the booking's rate does not rewrite existing rooms (assumed; see below). |
| A cancelled booking on the summary | It stays as a line marked cancelled, left out of the totals. | TC-13-11 step 2 expects that line. |

Assumed by the draft, to confirm when convenient: changing a booking's rates later changes only the defaults of rooms made afterwards, not the rooms already made (TC-13-14, step 6).

## 16. TB-14: cases expected to fail

Read from the code, not yet run. Two shared procedures were corrected on 2026-12-12 while drafting: SP-06 now gives its first two passengers the fixed names `Ada Testone` and `Ben Testtwo`, and SP-07 step 5 no longer asks to save each room, because an assignment is saved when it is picked.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-14-01, steps 4 and 5 | The view of a room is kept. | The mapping `TripRoom` has no field for it. The badge `SEA` shows until a reload, then is gone. | mapping `TripRoom` |
| TC-14-05, step 2 | A full room refuses another passenger (REQ-ROOM-002). | The dialog shows `Room capacity reached` but every name stays clickable, and the server does not check. A third passenger goes into a double room. | `refreshAssignPaxList`, `GroupManagerFacade.updateRoomPaxList` |
| TC-14-06, step 3 | A passenger already in another room of the hotel is refused (REQ-ROOM-002). | The page hides such passengers only as it loaded them; the server checks only the room being changed. Two windows put one passenger in two rooms. | `getUnassignedPax`, `updateRoomPaxList` |
| TC-14-11 | Unsaved changes are warned about (REQ-UX-001). | No groups page tracks them. | - |
| TC-14-13 | Lowering the places of a room below its passengers is refused with `Remove passengers first`. | Nothing checks it; the badge reads `2/1`. | `saveRoom` |

Expected to pass, from the code: adding, editing and deleting rooms (deleting frees the passengers: `NTSGroupService.deleteTripRoom`), Auto-Add, assigning and removing passengers, and the escaping of names.

## 17. TB-14: found while drafting, and questions

Found:

1. **A room's notes are never shown.** They are stored and editable, but the card does not show them. Low; no case.
2. **Room numbers can come back.** The next number is the highest plus one, so deleting the highest room hands its number to the next room (TC-14-09, step 4). Harmless while numbers are only labels.
3. **A capacity can be lowered below the passengers in the room.** Nothing checks it; the badge then reads `3/2`. Now TC-14-13.
4. **`1 rooms`.** No singular, as on the other pages. Low; no case.

Answered by the owner on 2026-12-12:

| Question | Answer | Effect |
|---|---|---|
| Lowering the capacity of an occupied room | Refuse it with the error `Remove passengers first`. | TC-14-13 added: capacity, room type and extra bed. |
| The room types | The requirement follows the page. | REQ-ROOM-001 in `doc/features/groups/requirements.md` now lists Single, Double, Twin, Triple, Quad and Suite, and `implementation.md` was brought in line (not committed). The constant `ROOM_TYPES` in `groups-core.js` still holds `KING BED` and `SPLIT BEDS`; nothing uses it. |

## 18. TB-15: cases expected to fail

Read from the code, not yet run.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-15-01, steps 6 and 7 | Duration and meeting point are kept. | The mapping `TripService` has no field for them. They show until a reload, then are gone. | mapping `TripService` |
| TC-15-03 | The variant of the product and the guide or driver can be entered (REQ-ACT-001). | The dialog has neither. The lookup returns products, not variants. `guideName` is stored but cannot be entered. | `groups-activities.html` |
| TC-15-05 | A warning for an activity outside the group's stay (REQ-VAL-001). | No comparison with the group's dates. | `saveActivity` |
| TC-15-09 | An extra cost in another currency is converted. | The amounts are added as they are: 100 USD counts as 100 AED. | `GroupManagerFacade` (`extraCostTotal`) |
| TC-15-12 | Offline tickets can be assigned to a group activity from the Offline Tickets pages (REQ-ACT-001). | `OfflineAPI.assignGroup` exists, but no page calls it. Only the API does. | `offline-tickets-common.js` |
| TC-15-13, steps 2 to 4 | Deleting an activity with sold tickets returns them to stock. | The database refuses the delete (foreign key, no `ON DELETE`); the page shows `Failed to delete activity: Cannot delete trip service <n>`. The transaction rolls back, so nothing is half deleted, but the activity stays. | `NTSGroupService.deleteTripService`, migration 0028 |
| TC-15-16 | Unticking Transfer Included asks whether to delete the transfer. | Nothing asks; the transfer stays. | `autoCreateTransferForActivity`, `saveActivity` |
| TC-15-11, steps 4 and 5 | After 4 of 6 tickets, Tickets Purchased stays off and the icons stay red. | `assignTicketsToGroup` ticks the flag on any assignment; the card's and the summary's icons turn green. | `OfflineTicketFacade.assignTicketsToGroup` |
| TC-15-14 | Unsaved changes are warned about (REQ-UX-001). | No groups page tracks them. | - |

Expected to pass, from the code: adding and editing activities, the totals, deleting with extra costs, requirements and the linked transfer, extra costs, ticket requirements, the fulfilled counts and **Tickets Purchased** after an assignment by the API, and the escaping.

## 19. TB-15: found while drafting, and questions

Found:

1. **Tickets Purchased is set by any assignment.** `assignTicketsToGroup` ticks it even when only 4 of 6 tickets are assigned (TC-15-11, step 4). The card still says `Tickets needed`, because the requirements win, but the flag alone says otherwise.
2. **Assigning tickets does not check the requirement.** Tickets of any attraction can be assigned to any activity, and more than the requirement asks for. Not in the requirements; no case.
3. **Unticking Transfer Included leaves the transfer.** `autoCreateTransferForActivity` only creates. Now TC-15-16.
4. **Extra costs and requirements are deleted without a confirmation**, unlike activities, rooms and bookings. Low; no case.
5. **Each run sells test tickets.** TC-15-11 to 13 sell about 9 tickets of `TQA Aquarium` to cancelled test groups. SP-04 step 5 needs topping up, with invented ticket files.

Answered by the owner on 2026-12-12:

| Question | Answer | Effect |
|---|---|---|
| Deleting an activity with sold tickets | Return the tickets to stock. | TC-15-13 rewritten: the confirmation names the tickets, the activity is deleted, and the ticket reads `AVAILABLE` with no activity. What happens to the group sale record (status `GROUP_ASSIGNED`) is left to the implementation. |
| Unticking Transfer Included | Ask first; delete the transfer if the user agrees. | TC-15-16 added. |
| Tickets Purchased on a partial assignment | Option (a): set the flag only when every requirement is fulfilled. | TC-15-11 steps 4 to 8 check the flag, the card's icon and the summary's icon after 4 and after 6 of 6 tickets. |

The explanation given to the owner: an activity has two separate ticket signals, the flag **Tickets Purchased** and the table of ticket requirements (Needed and Fulfilled). An assignment through the API sets the flag at once, even for 4 of 6 tickets. The pages then disagree: the activity card's ticket icon, the summary's activity icon and the schedule export (`ScheduleExcelService`) read the flag and show the tickets as done, while the card's pill, the groups list and the alerts read the requirements and show `Tickets needed`.

## 20. TB-16: cases expected to fail

Read from the code, not yet run.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-16-02, step 2 | A supplier name typed without picking from the list is refused, as on the hotel and activity pages. | It is saved without a word. The mapping keeps only `partnerid` and reads the name back from the CRM, so the typed name is gone after a reload and the transport shows `Not booked`. | `saveTransport`, mapping `TripTransport` |
| TC-16-05, step 2 | The transport being edited is highlighted (REQ-TXP-004). | The edit is a dialog; no row is marked. | `renderTransportTable` |
| TC-16-06 | A transport is deleted (REQ-TXP-003). | `groups/transport/delete` does not exist and is not in `api-roles.properties`. The same gap as passengers (TC-12-08) and hotel bookings (TC-13-10). A transfer is deleted only with its activity. | `doDeleteTransport` |
| TC-16-08 | Unsaved changes are warned about (REQ-UX-001). | No groups page tracks them. | - |

Expected to pass, from the code: adding and editing with a supplier from the CRM, every other field stored, the required fields, the order of the list, completing an activity's transfer, and the escaping.

## 21. TB-16: found while drafting, and questions

Found:

1. **Three delete endpoints are missing in groups.** Passengers, hotel bookings and transports all call a `delete` endpoint that `GroupApi` does not have. Rooms, activities, extra costs and ticket requirements have theirs.
2. **The column `suppliername` is never written by the page.** `buildTransportAlerts` treats a transport as booked when it has a supplier name or a supplier id; only the id is ever set.
3. **The duration takes whole hours only** (`step="1"`), while an activity's duration takes halves. Low; no case.
4. **`1 transports`.** No singular. Low; no case.

Answered by the owner on 2026-12-12:

| Question | Answer | Effect |
|---|---|---|
| A supplier that is not in the CRM | Refuse it. | TC-16-02 stands as drafted: a notice to pick a supplier from the list. |

## 22. TB-18: cases expected to fail

Read from the code, not yet run. The tenant comes from the realm of the sign-in token, and each tenant has its own database, so the isolation cases are expected to pass. What they guard is that this stays so.

| Case | Expected | What the code does | Where |
|---|---|---|---|
| TC-18-03 | A manager manages groups. | Every groups endpoint allows only `agent` and `admin`; realm roles are not composite. The manager gets `ERR0008` everywhere (section 3, finding 3). | `config/api-roles.properties` |
| TC-18-09, step 3 | A save over someone else's newer change is refused with a "changed by someone else" message (REQ-NFR-007). | The second save writes the whole passenger as its dialog loaded it, so the first agent's phone is lost. No version check. | `savePax`, `groups/pax/write` |
| TC-18-10 | Reading passport data is logged with user, group and what was read (REQ-NFR-005). | The log has `BEGIN APICALL <endpoint> for <user>` only. | `GroupApi` |
| TC-18-12, step 2 | A link to an unknown group says it does not exist. | The summary shows an empty `Unnamed Group`. Nothing of the other tenant shows, so isolation holds; only the message is missing. | `groups-summary.js` `loadGroupData` |
| TC-18-08 | HTTP is sent to HTTPS. | Depends on the web server of the environment, not on TQPro. Unknown until run. | - |

## 23. TB-18: found while drafting, and questions

Found:

1. **REQ-NFR-004 disagreed with the owner's decisions.** It named the roles Admin, Manager, User and Viewer, and limited users to their own groups. Rewritten on 2026-12-12 (see below).
2. **The Groups menu shows for every role.** A finance or guest user sees **Groups** in the menu and gets error notices on every page. Hiding it is not in the requirements; no case.
3. **Untested in wave 1:** the 4-hour session expiry and the logging of failed sign-ins (REQ-NFR-003). The first needs a four-hour wait; the second belongs to Keycloak, outside groups.

Answered by the owner on 2026-12-12:

| Question | Answer | Effect |
|---|---|---|
| REQ-NFR-004 | Rewrite it to the real roles. | `doc/features/groups/requirements.md` now names guest, agent, manager, finance and admin: agents edit every group of the tenant, managers and admins as agents (admins also master data and users), finance and guest have no access to groups, and the API enforces it. Not committed. |
| Concurrent edits | Refuse the later save with "changed by someone else". | TC-18-09 is now a negative case: the second save is refused, nothing is lost, and a save after a reload succeeds. The same rule should hold for every groups record; only the passenger is tested in wave 1. |
