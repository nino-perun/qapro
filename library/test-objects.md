# Test objects

This page is for testers, test leads and agents who write, tag or select the test cases of TQPro. It defines the test objects and the priorities of a test case. A test object groups the test cases that touch one domain.

The list grows wave by wave. Wave 1 (inbound groups) defines the cross-cutting objects and the objects of inbound groups. The key ranges are kept free for the later waves:

| Keys | Area |
|---|---|
| TO-01 to TO-09 | Cross-cutting objects and the platform |
| TO-10 to TO-19 | Inbound groups (wave 1) |
| TO-20 to TO-29 | Outbound groups (wave 2) |
| TO-30 and up | The other features (wave 3) |

## How a test case uses this page

Each test case names its test objects, its priority and what it uses, in three lines after its line **Verifies**.

```
**Test objects.** TO-12, TO-02

**Priority.** High

**Uses.** GRP-AGENT, SP-04
```

A case names one test object at least that is not cross-cutting. The first test object of a case gives the subsystem of a ticket raised from it, so put the domain object first.

The subsystems are the components of TQPro, as the field Subsystem of the YouTrack project `TQ` (TripQlub) names them (checked on 2026-12-26 against the copy in `TQAT`): `tqpro-api`, `tqpro-app` and `tqpro-common`; the plugins `tq-odoo`, `tq-rayna`, `tq-gglbl`, `tq-tiqets`, `tq-gflights` and `tq-whatsapp`; and the portals `web-adm`, `web-b2b` and `web-pub`. The default subsystem of a test object is where most of its faults are expected. The tester changes it on the ticket when the fault lies elsewhere.

## The Test Object List

| ID | Name | Kind | Scope | Default subsystem | Main books |
|---|---|---|---|---|---|
| TO-01 | Access control | cross-cutting | Who may open a page or call an endpoint. The refusals for a missing sign-in, an expired session and a role that the endpoint does not allow (`config/api-roles.properties`). | tqpro-api | TB-18 |
| TO-02 | Tenant isolation | cross-cutting | One tenant never reads or changes the data of another, through a page, a link with another tenant's identifier, a lookup or an export. | tqpro-api | TB-18 |
| TO-03 | Page behaviour | cross-cutting | The shared behaviour of the admin portal pages: the warning for unsaved changes, loading indicators, success and error notices, confirmation dialogs and the layout on smaller screens. | web-adm | TB-10 to TB-16 |
| TO-04 | Master data lookups | cross-cutting | The search fields that read master data: partner agencies and transport suppliers from the CRM, hotels from the hotel master, and activities with their variants from the product catalogue. Matching, the two-character start and the matched or unmatched cue. | tq-odoo | TB-10, TB-13, TB-15, TB-16 |
| TO-10 | Group record and status | domain | Creating and editing an inbound group: name, partner agency, arrival and departure, passengers, nights, leader, contact, deadlines and currency. The status lifecycle from IN PREPARATION to DEPARTED. The list page with its card strip, its filter by partner, dates and status, and the opening of a group. | web-adm | TB-10 |
| TO-11 | Schedule | domain | The schedule table of the list page: events of the selected range grouped by date, the readiness alerts, printing and the Excel download. The calendar page of a group is postponed and has no cases until it is finished. | web-adm | TB-10 |
| TO-12 | Passengers | domain | Adding, editing and deleting passengers of a group, the calculated age, the placeholders made by Autofill, the Excel template, and the Excel import with its report of row errors. The Excel export of passengers exists only for outbound groups (wave 2). | web-adm | TB-12 |
| TO-13 | Accommodation | domain | The hotel bookings of a group: hotel, check-in and check-out, the calculated nights, meal plan, rate type, confirmation number, booking status, cost and sale rates, currency taken from the group, deleting a booking and its rooms. | web-adm | TB-13 |
| TO-14 | Rooming | domain | The rooms of each hotel booking: room type, capacity, extra bed, room number, cost and price, notes. Assigning passengers to rooms and removing them, the capacity limits, one room per passenger in a hotel, the count of unassigned passengers and adding rooms automatically. | web-adm | TB-14 |
| TO-15 | Activities | domain | The activities and services of a group: product and variant, date and time, duration, adult and child counts, costs and prices, tickets and transfers, meeting point and notes. Extra costs of an activity, its ticket requirements and their fulfilled counts from assigned offline tickets. | web-adm | TB-15 |
| TO-16 | Transport | domain | The ground transport of a group: description, start and end, from and to, supplier, vehicle type, driver and telephone, cost, price and currency. | web-adm | TB-16 |
| TO-17 | Financial summary and quotation | domain | The summary page of a group: its cards and the financial summary of rooms, activities and transport, with margins, sub-totals, totals and the include or exclude choice. The quotation page and the PDF quotation, itemised or as a summary. | web-adm | TB-11 |
| TO-18 | Booking from a group | domain | Making a TQPro booking from an inbound group on the summary page, and what the booking carries over from the group. | tqpro-app | TB-11 |

## Priorities

| Priority | A failure of the case would |
|---|---|
| Critical | Let one tenant read or change the data of another. Show a passenger's passport number or contact details to someone outside the tenant. Lose or corrupt the data of a group. Put a wrong amount into a quotation or a booking that goes to a partner. Stop every user of a tenant from signing in. |
| High | Make a part of inbound groups unusable, such as the passengers or the rooming of a group, with no way round it. Let a role do what it must not do. Show a wrong total, margin or count on a page that staff rely on to quote. |
| Normal | Break a feature where a way round exists, such as a lookup that can be replaced by typing, or break a secondary path, such as an export or a print. |
| Low | Show a cosmetic fault that affects no function and no data, such as an alignment, a label or a colour. |
