# Shared procedures

This page holds the blocks of steps that several test cases of TQPro repeat. A case names the procedures it uses in its line **Uses.** The portal shows a procedure inline as one step with its sub-steps.

A value in braces inside a procedure, such as `{tenant_code}`, is taken from the case that runs the procedure. The portal shows it as a gap and does not fill it.

Procedures SP-01 to SP-04 make the shared test accounts and master data. The test lead or the administrator of the environment runs them once for each environment, not in every run. Procedures SP-05 and later are run by the tester inside a case.

## SP-01 Provision a test tenant

**Needs.** server, platform_admin. Only the administrator of the environment runs it.

**Steps.**

1. Check that the tenant code starts with `tqa-`, such as `tqa-alpha`. Runners and testers use no other tenant.
2. Check that the host `{tenant_code}.{platform_domain}` resolves. On AWS testing the wildcard record `*.test.perunapps.com` covers it. On the lab, add the record to the lab DNS first.
3. On the orchestration host of the environment, run the provisioning script as section 2 of `doc/operations/tenant-provisioning.md` in the TQPro repository says. Give the platform-admin secret through the environment, as the runbook says, never on the command line.

   ```bash
   scripts/platform/tenant-provision.sh {tenant_code} "{tenant_name}" {admin_mailbox}
   ```

4. Check the result with section 3 of the same runbook: the realm, the tenant row, the tenant database, the web server block and the certificate.
5. Open the mail of `{admin_mailbox}` and set the password of the tenant's first administrator. Keep it to yourself.
6. Write the tenant's identifier into the environment's column of `test-data.md`, in a pull request of the qa repository.

**Undo.** Nothing. Test tenants are kept for later runs. A run that failed half way is undone with `tenant-rollback.sh --state`, as section 4 of the runbook says.

**Source.** Written on 7 December 2026 for wave 1, from `doc/operations/tenant-provisioning.md`.

## SP-02 Sign in to the admin portal of a test tenant

**Needs.** browser.

**Steps.**

1. Open a new private window of the browser. Use one private window for each person of a case.
2. Open `https://{tenant_host}/`. The browser goes to the sign-in page of the tenant's realm.
3. Sign in as the test account the case names. Enter the one-time code when the realm asks for one.
4. The admin portal opens with the user's name in the top bar.

**Undo.** Sign out with the user menu, then close the private window.

**Source.** Written on 7 December 2026 for wave 1.

## SP-03 Create a user of a test tenant with one role

**Needs.** tenant_admin, mail. The tenant's first administrator runs it.

**Steps.**

1. Sign in to the Keycloak administration console of the realm `{tenant_code}` as the tenant's first administrator.
2. Under **Users**, press **Add user**. Fill in a user name, a first name and a last name, and the address of a mailbox that you read as `{user_mailbox}`. Set **Email verified** on, and press **Create**.
3. Under **Role mapping**, press **Assign role** and give the user exactly one realm role: `{role}`. Remove any other role of TQPro (`guest`, `agent`, `manager`, `finance` or `admin`) that the user holds.
4. Under **Credentials**, send the action **Update password** by mail. The mail goes out through the realm's outgoing mail setup, which provisioning sets. The user sets a password from the mail and keeps it to themselves.
5. Copy the user's identifier from the address of the user's page, and write it into the environment's column of `test-data.md` in a pull request.

**Undo.** Nothing. Test users are kept. To retire a user, set **Enabled** off.

**Source.** Written on 7 December 2026 for wave 1. The realm roles are those of `KeycloakRealmProvisioner.REALM_ROLES`.

## SP-04 Load the groups master data into a test tenant

**Needs.** crm, tenant_admin. Each tenant may have a CRM of its own, so run it for each test tenant.

**Steps.**

1. In the CRM of the tenant, make sure that these companies exist and are active. Make each one a company, not a person, with no parent company.

   | Name | Use |
   |---|---|
   | `TQA Partner Alpha Tours` | The partner agency of most groups |
   | `TQA Partner Beta Travel` | A second partner, for the filter by partner |
   | `TQA Transport LLC` | The transport supplier. It is marked as a vendor, so that its supplier rank is above 0. |

2. In the CRM of the tenant, make sure that these activity products exist:

   | Name | Variants |
   |---|---|
   | `TQA Desert Safari` | `Standard` and `Premium` |
   | `TQA City Tour` | One variant only |

3. In the admin portal, on the hotel list, make sure that these hotels exist, each with a default room rate:

   | Name | Default room rate |
   |---|---|
   | `TQA Hotel Marina` | 400 AED |
   | `TQA Hotel Desert` | 550 AED |

4. On the page **Incoming Groups**, open the filter and type `TQA P`. Both partner agencies are offered. This proves that the lookup reads them.
5. As `ALPHA-ADMIN`, on the page **Offline Tickets — Attractions**, make sure that the attraction `TQA Aquarium` exists and is active. On **Offline Tickets — Inventory**, filter by `TQA Aquarium`: at least 10 tickets must have the status Available. If fewer are, upload a batch of invented tickets for it on **Offline Tickets — Batch Upload**. Each run of TB-15 sells about 9 of them to test groups, so the stock needs topping up between runs.

**Undo.** Nothing. The master data is kept for later runs. Never rename it: the cases name it as a literal value.

**Source.** Written on 7 December 2026 for wave 1. Partners and suppliers come from the CRM (`CustomerApi.getCompanyLookupImpl` and `getSupplierLookupImpl`), products from the CRM (`ProductFacade`), hotels from the tenant database (`hotel/hotelLookup`). Step 5 was added on 12 December 2026 for TB-15: the ticket requirements of an activity choose from the offline-ticket attractions (`offline/attraction/list`), and only offline tickets can fulfil them.

## SP-05 Make a test group

**Needs.** browser.

**Steps.**

1. Sign in as the agent of the case with SP-02, and open **Inbound Groups** under **Groups** in the side menu. The page **Incoming Groups** (`groups-list.html`) opens.
2. Press **New Group** (`#btnCreateGroup`).
3. In **Partner Agency**, type `TQA Partner Al` and pick `TQA Partner Alpha Tours` from the list.
4. Fill in **Group Name** `{group_name}`, **Arrival Date/Time** `{arrival}` at 10:00, **Departure Date/Time** four days later at 18:00, **Passengers** 6, **Nights** 4 and **Currency** AED. Leave **Status** at **In Preparation**.
5. Press **Save Group** (`#btnSaveGroup`). The notice `Group created successfully` shows, and the page **Group Summary** of the group opens.
6. Write down the group identifier from the address of the summary page (`groupId=`).

**Undo.** A group cannot be deleted. On **Incoming Groups**, press **Edit** on the group's card, set **Status** to **Cancelled** and press **Save Group**.

**Source.** Written on 7 December 2026 for wave 1, from REQ-GRP-001.

## SP-06 Fill a test group with passengers

**Needs.** browser.

**Steps.**

1. Open the group and go to its passengers page (`groups-passengers.html`).
2. Press **Autofill** (`#btnAutofill`). The dialog **Autofill Passengers** shows **Number of Passengers** `6`. Press **Create Passengers**. The notice `Created 6 placeholder passenger(s)` shows, and six passengers appear, named `Passenger 1` to `Passenger 6`.
3. Open `Passenger 1` and set **First Name** `Ada`, **Last Name** `Testone`, **Gender** **Female**, **Date of Birth** `1985-03-12` and **Age** her age on the day of the run. Press **Save**. Open `Passenger 2` and set `Ben`, `Testtwo`, **Male**, `1983-07-04` and his age, and press **Save**. The other four keep the names `Passenger 3` to `Passenger 6`.

**Undo.** Nothing beyond the undo of SP-05. The passengers stay with the cancelled group.

**Source.** Written on 7 December 2026 for wave 1, from REQ-PAX-001 and REQ-PAX-002. Corrected on 12 December 2026 to the names that `confirmAutofill` in `groups-passengers.js` gives. Step 3 gives fixed names since 12 December 2026, so that later steps can name the passengers.

## SP-07 Add a hotel booking with rooms to a test group

**Needs.** browser.

**Steps.**

1. Open the group and go to its accommodation page (`groups-accommodation.html`).
2. Press **Add Hotel**. Type `TQA Hotel Ma` in **Hotel** and pick `TQA Hotel Marina`. Keep the dates that the dialog proposes, the group's arrival and departure, and set **Status** to **Confirmed**. **Nights** shows 4. Press **Save**.
3. The dialog **Set Up Rooms** asks `Hotel added. Would you like to set up rooms now?`. Press **Continue**. The page **Rooming List** (`groups-rooming.html`) of the booking opens.
4. Press **Auto-Add**. Keep **Room Type** **Double** and **Number of Rooms** `3`, and press **Create Rooms**. The notice `Created 3 room(s)` shows.
5. In the first room, press **Assign Passenger** and pick `Ada Testone`, then `Ben Testtwo`; each pick is saved at once. Press **Close**. Do the same with `Passenger 3` and `Passenger 4` in the second room, and `Passenger 5` and `Passenger 6` in the third. The header reads `6/6 passengers assigned`.

**Undo.** Nothing beyond the undo of SP-05. The booking and its rooms stay with the cancelled group.

**Source.** Written on 7 December 2026 for wave 1, from REQ-ACC-001, REQ-ROOM-002 and REQ-ROOM-006. Steps 4 and 5 corrected on 12 December 2026: an assignment is saved when it is picked, and there is no room to save afterwards.

## SP-08 Read the API log of a failed step

**Needs.** server.

**Steps.**

1. On the API host of the environment, read the log of the service `tlinq` for the time of the failed step.

   ```bash
   journalctl -u tlinq --since "{step_time}" --until "{step_time_plus_5m}"
   ```

2. Find the lines `BEGIN APICALL` and `END APICALL` of the call that the step made, such as `createBookingFromGroup`.
3. Copy the lines from `BEGIN` to `END`, with any line marked `SEVERE`, into a text file. Remove any token, password or passport number from it. Attach the file as evidence of the step.

**Undo.** Nothing.

**Source.** Written on 7 December 2026 for wave 1. The service name is that of `doc/operations/server-setup/jsvc-setup.md`.

## SP-09 Give a test group one event of each kind

**Needs.** browser.

**Steps.**

1. Open the group `{group_name}` with **Manage** on its card, then go to **Group Accommodation**. Press **Add Hotel** and add `TQA Hotel Marina` with **Check-in** `{arrival}` at 14:00, **Check-out** `{departure}` at 11:00, **Status** **Confirmed** and **Confirmation Number** `TQA-CONF-1`. Press **Save**. In the dialog **Set Up Rooms**, press **Cancel**.
2. Go back to the summary, then to **Group Transportation**. Press **Add Transport** and add **Description** `Airport pickup`, **Supplier** `TQA Transport LLC` and **Start Time** `{arrival}` at 10:30. Leave **Driver** and **Driver Phone** empty and **Confirmed** off. Press **Save**.
3. Go back to the summary, then to **Group Activities**. Press **Add Activity** and add `TQA Desert Safari` at `{day_two}` 15:00, with **Has Tickets** on, **Tickets Purchased** off and **Transfer Included** off. Add no ticket requirement. Press **Save Activity**. Leave **Transfer Included** off: saving an activity with it on adds a transport `Transfer: <activity>` of its own, which a case turns on only where it checks it.

**Undo.** Nothing beyond the undo of SP-05. The events stay with the cancelled group.

**Source.** Written on 8 December 2026 for TB-10, from the schedule of `implementation.md`, section 5.3.

## SP-10 Give a test group priced items

**Needs.** browser.

The amounts are chosen so that each total of the financial summary is easy to check by hand. Everything is in AED. The cost and price of a room are for one room and one night, as the owner decided on 2026-12-12: three rooms for four nights at 375 AED make 4500 AED.

**Steps.**

1. Open the group `{group_name}` with **Manage** on its card, then press **Accommodation**. Press **Add Hotel** and add `TQA Hotel Marina` with **Check-in** `{arrival}` at 14:00, **Check-out** `{departure}` at 11:00, **Status** **Confirmed**, **Confirmation Number** `TQA-CONF-2` and **Currency** AED. Press **Save**.
2. The dialog **Set Up Rooms** asks whether to set up rooms now. Press **Continue**. The page **Rooming List** opens. Press **Auto-Add**, and fill in **Room Type** **Double**, **Number of Rooms** `3`, **Cost per Room** `300` and **Price per Room** `375`, the rates of one night. Press **Create Rooms**. Three rooms appear, each with `Cost: 300.00 | Price: 375.00`.
3. Press **Back to Accommodation**, then **Back to Summary**, then **Transportation**. Press **Add Transport** and add **Supplier (Transport Company)** `TQA Transport LLC`, **Description** `Airport pickup`, **Start Time** `{arrival}` at 10:30, **Vehicle Type** **14-Seater**, **Cost** `300`, **Price** `400` and **Currency** AED. Press **Save**.
4. Press **Back to Summary**, then **Activities**. Press **Add Activity**, type `TQA Desert` in **Activity/Product** and pick `TQA Desert Safari`. Fill in **Date/Time** `{day_two}` at 15:00, **Adults** `4`, **Children** `2`, **Currency** AED, **Adult Cost (per person)** `150`, **Adult Price (per person)** `200`, **Child Cost (per person)** `75` and **Child Price (per person)** `100`. Leave **Has Tickets** and **Transfer Included** off. Press **Save Activity**.
5. Press **Back to Summary**. The **Financial Summary** shows four lines and the totals `4650.00`, `5900.00` and `1250.00`.

**Undo.** Nothing beyond the undo of SP-05. The items stay with the cancelled group.

**Source.** Written on 12 December 2026 for TB-11, from REQ-FIN-001 and REQ-FIN-002, and from `createFinancialSummary` in `tqweb-adm/js/modules/groups-summary.js`.

## SP-11 Read the passengers of a group in the tenant database

**Needs.** database. A developer or the administrator of the environment runs it, with read-only access.

**Steps.**

1. Connect read-only to the tenant database of `{tenant_code}` on the database server of the environment. Its name is `tlinq_` followed by the tenant code with dashes made underscores, such as `tlinq_tqa_alpha` (`doc/operations/tenant-provisioning.md`).
2. Run this query:

   ```sql
   SELECT id, paxfname, paxlname, passportnum
   FROM nts.trippax
   WHERE groupid = {group_id}
   ORDER BY id;
   ```

3. Copy the result into a text file and attach it as evidence of the step. The test passengers hold invented passport numbers only (TB-01, section 5), so the file may be attached as it is.

**Undo.** Nothing. The query changes nothing.

**Source.** Written on 12 December 2026 for TB-12, from `TrippaxEntity` in `tqapp` (table `nts.trippax`).

## SP-12 Assign offline tickets to an activity of a group through the API

**Needs.** browser, api.

The admin portal has no page that assigns offline tickets to a group activity; only the endpoint `offline/sale/assign-group` does (see TC-15-12). This procedure calls it from the browser console, with the session of the signed-in user. The case gives the group {group_id}, the activity's name and the number of tickets.

**Steps.**

1. Signed in as the user that the case names, open **Group Activities** of the group. Open the developer tools of the browser at the tab **Console**.
2. Run `const { tlinq } = await import('./js/modules/globals.js');`.
3. Run `const svc = (await tlinq('groups/tripservice/list', { session: '', groupId: {group_id} })).find(s => s.serviceName === 'TQA Desert Safari');` with the activity's name of the case, then `svc.tripServiceId`. A number shows. If it reads `undefined`, the name is wrong; stop.
4. Run `const att = (await tlinq('offline/attraction/list', { session: '' })).find(a => a.name === 'TQA Aquarium');`, then `const tix = await tlinq('offline/ticket/search', { session: '', attractionId: att.attractionId, status: 'AVAILABLE' });`, then `tix.length`. The number must be at least the number of tickets of the case. If it is not, top up the stock with step 5 of SP-04.
5. Run `await tlinq('offline/sale/assign-group', { session: '', ticketIds: tix.slice(0, 6).map(t => t.ticketId), tripServiceId: svc.tripServiceId });` with the number of tickets of the case in place of `6`. The answer has a `cartReference` that starts with `GRP-` and lists that many tickets.
6. Copy the output of steps 3 to 5 into a text file and attach it as evidence. It holds no token.

**Undo.** None. The tickets stay sold to the cancelled test group. They come out of the stock of SP-04, step 5.

**Source.** Written on 12 December 2026 for TB-15, from REQ-ACT-001 and `OfflineTicketFacade.assignTicketsToGroup`, which marks the tickets sold, links them to the activity, and sets the activity's **Has Tickets** and **Tickets Purchased**.

