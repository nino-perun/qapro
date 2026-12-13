# TB-18 Access and tenant isolation in groups

This book is for the tester who checks who may use the groups pages and endpoints of the admin portal, and that one tenant never sees or changes the groups of another. Read [TB-01](TB-01-conventions-of-the-groups-books.md) first, especially section 4 on people and accounts.

Each person works in a private window of their own (SP-02). The cases that call an endpoint directly do it from the browser console with the person's own session, as SP-12 does; they never copy a token.

## How TQPro decides who and which tenant

1. The API reads the user, the roles and the tenant from the sign-in token. The tenant is the realm that issued the token, not the address of the page. Each tenant has its own database, so a request can only read and write its own tenant's data.
2. `config/api-roles.properties` lists the roles that may call each endpoint. Every groups endpoint allows `agent` and `admin`. A refused call answers HTTP 403 with the error code `ERR0008` and the message `User is not authorized to access this API.`, and the page shows it in an error notice, such as `Failed to load groups: User is not authorized to access this API.`.
3. By the owner's decisions of 2026-12-07, any agent may edit any group of the tenant, and a manager may do everything an agent may (TB-01, section 4). This replaces the line of REQ-NFR-004 that limits users to their own groups.

## The console calls of this book

In the console of a signed-in window, the first call is always:

`const { tlinq } = await import('./js/modules/globals.js');`

A call that the API refuses ends in an error that shows `errorCode` and `errorMessage`. Copy the console's output into a text file and attach it as the evidence of the step. It holds no token.

---

## TC-18-01 An agent edits a group that another agent made

**Verifies** the owner's decision of 2026-12-07 (TB-01, section 4) and REQ-NFR-004: any agent of the tenant may edit any group of the tenant.

**Test objects.** TO-01, TO-10, TO-12

**Priority.** High

**Uses.** GRP-AGENT, GRP-AGENT-2, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. `GRP-AGENT-2` is signed in, in a window of their own, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-01 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT-2`, find {group_name} and press **Manage**. | The summary of {group_name} opens. |
| 2 | Press **Passengers**, add `Test Second` with **Add Passenger**, and press **Save**. | The notice `Passenger added successfully` shows. |
| 3 | Go to **Incoming Groups**, press **Edit** on the card of {group_name}, set **Group Leader** to `Second Agent`, and press **Save**. | The notice `Group updated successfully` shows. |
| 4 | As `GRP-AGENT`, reload **Incoming Groups**, press **Edit** on the card of {group_name}, then **Cancel**. Open the group with **Manage**, then **Passengers**. | **Group Leader** reads `Second Agent`. `Test Second` is listed among the passengers. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** The groups endpoints in `config/api-roles.properties` allow every `agent`; `GroupManagerFacade` does not check who made a group.

---

## TC-18-02 An administrator manages groups

**Verifies** REQ-NFR-004: administrators have full access, including groups.

**Test objects.** TO-01, TO-10, TO-12

**Priority.** Normal

**Uses.** ALPHA-ADMIN, SP-02, SP-05

**Preconditions.**

1. `ALPHA-ADMIN` is signed in, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-02 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `ALPHA-ADMIN`, make the group {group_name} with SP-05. | The notice of SP-05 shows, and the card of {group_name} is listed. |
| 2 | Press **Manage**, then **Passengers**, and add `Test Admin`. | The notice `Passenger added successfully` shows. |
| 3 | Press **Back to Summary**. | The summary of {group_name} shows its details without an error notice. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** The groups endpoints in `config/api-roles.properties` allow `admin`.

---

## TC-18-03 A manager manages groups

**Verifies** the owner's decision of 2026-12-07 (TB-01, section 4) and REQ-NFR-004: a manager may do everything an agent may in groups, including the lookups the pages use.

**Test objects.** TO-01, TO-10, TO-13, TO-15, TO-04

**Priority.** High

**Uses.** GRP-MANAGER, SP-02, SP-04, SP-05

**Preconditions.**

1. `GRP-MANAGER` is signed in, on **Incoming Groups**.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-03 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Look at the page. | The groups and the schedule load without an error notice. |
| 2 | As `GRP-MANAGER`, make the group {group_name} with SP-05, picking the partner `TQA Partner Alpha Tours` from the lookup. | The lookup offers the partner. The group is saved, and its card is listed. |
| 3 | Press **Manage**, then **Accommodation**, and add `TQA Hotel Marina` from the lookup with the proposed dates. Press **Cancel** in **Set Up Rooms**. | The lookup offers the hotel. The notice `Hotel added successfully` shows. |
| 4 | Press **Back to Summary**, then **Activities**, and add `TQA Desert Safari` from the lookup on the second day of the stay. | The lookup offers the activity. The notice `Activity added successfully` shows. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** Every groups endpoint in `config/api-roles.properties` allows only `agent` and `admin`, and TQPro's realm roles are not composite, so a user with only `manager` is refused (DRAFT-NOTES, section 3, finding 3).

---

## TC-18-04 A finance user is refused from the groups pages, negative

**Verifies** TB-01, section 4: a user with only the role `finance` may do nothing in groups yet. REQ-NFR-004: permissions are enforced on all operations.

**Test objects.** TO-01, TO-10, TO-12, TO-17

**Priority.** High

**Uses.** GRP-AGENT, GRP-FINANCE, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. `GRP-FINANCE` is signed in, in a window of their own.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-04 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of the summary of {group_name}, read by `GRP-AGENT`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open the summary of {group_name} and read the address. | Write down the number after `groupId=` as {group_id}. |
| 2 | As `GRP-FINANCE`, open **Groups**, then **Inbound Groups**. | The error notice `Failed to load groups: User is not authorized to access this API.` shows. No group is listed, and the schedule is empty. |
| 3 | As `GRP-FINANCE`, open `groups-summary.html?groupId=` followed by {group_id} on the tenant's host. | An error notice shows. Nothing of {group_name} shows: not its name, its partner, its amounts or its passengers. |
| 4 | Open `groups-passengers.html?groupId=` followed by {group_id}. | An error notice shows. No passenger is listed. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card, by `GRP-AGENT`.

**Source evidence.** `config/api-roles.properties` gives the groups endpoints to `agent` and `admin` only. `AuthenticationFilter` answers 403 with `ERR0008`, and `tlinq` in `globals.js` passes it to the page's error notice.

---

## TC-18-05 A guest is refused from the groups pages, negative

**Verifies** TB-01, section 4: a user with only the role `guest` may do nothing in groups.

**Test objects.** TO-01, TO-10, TO-13, TO-17

**Priority.** High

**Uses.** GRP-AGENT, GRP-GUEST, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. `GRP-GUEST` is signed in, in a window of their own.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-05 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of the summary of {group_name}, read by `GRP-AGENT`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open the summary of {group_name} and read the address. | Write down the number after `groupId=` as {group_id}. |
| 2 | As `GRP-GUEST`, open **Groups**, then **Inbound Groups**. | The error notice `Failed to load groups: User is not authorized to access this API.` shows. No group is listed. |
| 3 | Open `groups-summary.html?groupId=` followed by {group_id}, then `groups-accommodation.html?groupId=` followed by {group_id}. | An error notice shows on each. Nothing of {group_name} shows. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card, by `GRP-AGENT`.

**Source evidence.** `config/api-roles.properties`: no groups endpoint lists `guest`.

---

## TC-18-06 The groups endpoints refuse finance and guest users when called directly, negative

**Verifies** REQ-NFR-004: permissions are enforced on all operations, by the API and not only by the pages.

**Test objects.** TO-01, TO-10, TO-12, TO-15

**Priority.** Critical

**Uses.** GRP-AGENT, GRP-FINANCE, GRP-GUEST, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.
2. `GRP-FINANCE` and `GRP-GUEST` are signed in, each in a window of their own, on the home page of the admin portal.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-06 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of the summary of {group_name}, read by `GRP-AGENT`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open the summary of {group_name} and read the address. | Write down the number after `groupId=` as {group_id}. |
| 2 | As `GRP-FINANCE`, in the console, run the first call of this book, then `await tlinq('groups/group/loadExpanded', { session: '', groupId: {group_id} })`. | The call fails with `ERR0008` and `User is not authorized to access this API.`. No data of the group is returned. |
| 3 | Run `await tlinq('groups/pax/write', { session: '', groupId: {group_id}, paxFirstName: 'Test', paxLastName: 'Finance' })`. | The call fails with `ERR0008`. |
| 4 | Run `await tlinq('groups/tripservice/delete', { session: '', tripServiceId: 1 })`. | The call fails with `ERR0008`. |
| 5 | As `GRP-GUEST`, repeat steps 2 to 4. | Each call fails with `ERR0008`. |
| 6 | As `GRP-AGENT`, open **Passengers** of {group_name}. | No passenger `Test Finance` is listed. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card, by `GRP-AGENT`.

**Source evidence.** `AuthenticationFilter` checks each path against `config/api-roles.properties` before the endpoint runs.

---

## TC-18-07 A visitor who is not signed in is sent to sign in, and comes back to the page

**Verifies** REQ-NFR-003: users must sign in to use groups.

**Test objects.** TO-01, TO-17

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-07 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of the summary of {group_name}, read by `GRP-AGENT`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open the summary of {group_name}, read the address, then sign out with the user menu and close the window. | Write down the number after `groupId=` as {group_id}. |
| 2 | In a new private window, open `groups-summary.html?groupId=` followed by {group_id} on the tenant's host. | The browser goes to the sign-in page of the tenant's realm. Nothing of {group_name} shows before it. |
| 3 | Sign in as `GRP-AGENT`. | The summary of {group_name} opens, the page asked for in step 2. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `setGlobalHandlers({ requireAuth: true })` on each groups page, and the return address `ss_prelogin_loc` in `globals.js`.

---

## TC-18-08 The admin portal is served over HTTPS only

**Verifies** REQ-NFR-005: communication between the browser and the server uses HTTPS.

**Test objects.** TO-01, TO-10

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02

**Preconditions.**

1. None beyond the global preconditions.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `plain_address` | literal | The tenant's host of `TQA-ALPHA` with `http://` in front and `/groups-list.html` after, such as `http://tqa-alpha.vanevski.net/groups-list.html` on the lab. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | In a new private window, open {plain_address}. | The browser is sent to the same address with `https://`. No page is served over `http://`. |
| 2 | Sign in as `GRP-AGENT` and open the developer tools at the tab **Network**. Reload **Incoming Groups**. | Every request of the page, including those to `tlinq-api`, uses `https://`. The browser shows no warning about mixed content. |

**Postconditions.**

1. None.

**Source evidence.** The redirect belongs to the web server in front of the admin portal, not to TQPro's code.

---

## TC-18-09 A save over someone else's newer change is refused, negative

**Verifies** REQ-NFR-007: concurrent updates do not corrupt data. By the owner's decision of 2026-12-12, a save based on a record that someone else has changed in the meantime is refused with a message that the record was changed by someone else.

**Test objects.** TO-12, TO-03

**Priority.** High

**Uses.** GRP-AGENT, GRP-AGENT-2, SP-02, SP-05, SP-06

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and filled it with six passengers with SP-06.
2. `GRP-AGENT` and `GRP-AGENT-2` are signed in, each in a window of their own, both on **Group Passengers** of {group_name}.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-09 <date of the run>`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Both agents open `Passenger 3` with the pencil **Edit**. | Both dialogs show `Passenger 3`. |
| 2 | `GRP-AGENT` sets **Phone** to `+971500000301` and presses **Save**. | The notice `Passenger updated successfully` shows. |
| 3 | `GRP-AGENT-2`, in the dialog still open since step 1, sets **Email** to `third@example.com` and presses **Save**. | The save is refused with a message that the passenger was changed by someone else. The dialog stays open with the email typed. |
| 4 | Both agents reload the page and open `Passenger 3`. | The phone reads `+971500000301`. The email is empty. |
| 5 | `GRP-AGENT-2` sets **Email** to `third@example.com` again and presses **Save**. | The notice `Passenger updated successfully` shows. After a reload, `Passenger 3` has both the phone and the email. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `savePax` in `tqweb-adm/js/modules/groups-passengers.js` sends the whole passenger as the dialog loaded it, and `groups/pax/write` writes it over the stored one. Nothing compares versions. TC-11-17 shows the same for the quotation.

---

## TC-18-10 Reading the passport data of a group is logged

**Verifies** REQ-NFR-005: the system logs all access to sensitive data. A passenger's passport number is sensitive.

**Test objects.** TO-01, TO-12

**Priority.** Normal

**Uses.** GRP-AGENT, SP-02, SP-05, SP-08

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 and added the passenger `Test Passport` with **Passport Number** `TQA000601`.
2. A person with a shell on the API host of the environment takes part in step 2.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-10 <date of the run>`. |
| `read_time` | produced | Step 1. The time of the clock when the page finished loading. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open **Group Passengers** of {group_name}, and note the time. | The passenger shows `TQA000601`. Write the time down as {read_time}. |
| 2 | Read the API log around {read_time} with SP-08. | A record names the user `GRP-AGENT`, the group {group_name} or its number, and that its passengers' personal data were read. The record holds no passport number. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card.

**Source evidence.** `GroupApi` logs `BEGIN APICALL` with the endpoint and the caller, but neither the group nor what was read.

---

## TC-18-11 A user of another tenant sees only the groups of their own tenant

**Verifies** TO-02: one tenant never reads the data of another, on the list and the schedule.

**Test objects.** TO-02, TO-10, TO-11

**Priority.** Critical

**Uses.** GRP-AGENT, BETA-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 in `TQA-ALPHA`, arriving on {arrival}.
2. `TQA-BETA` holds the group `TQA Beta isolation group` (test data).
3. `BETA-AGENT` is signed in on the host of `TQA-BETA`, in a window of their own.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-11 <date of the run>`. |
| `arrival` | new | The date 14 days after the run. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `BETA-AGENT`, open **Groups**, then **Inbound Groups**, with no filter. | `TQA Beta isolation group` is listed. No group whose name starts with `QA TC-` is listed. |
| 2 | Look at the schedule on {arrival}. | No event of {group_name}. |
| 3 | As `GRP-AGENT`, open **Inbound Groups** of `TQA-ALPHA`. | {group_name} is listed, and `TQA Beta isolation group` is not. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card, by `GRP-AGENT`.

**Source evidence.** The tenant comes from the realm of the token (`AuthenticationFilter`), and each tenant has a database of its own (`TenantDataSources`).

---

## TC-18-12 A link to another tenant's group shows nothing of it

**Verifies** TO-02: a link that carries another tenant's identifier does not read that tenant's data.

**Test objects.** TO-02, TO-17, TO-12

**Priority.** Critical

**Uses.** GRP-AGENT, BETA-AGENT, SP-02, SP-05, SP-06

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 in `TQA-ALPHA` and filled it with six passengers with SP-06.
2. `BETA-AGENT` is signed in on the host of `TQA-BETA`, in a window of their own.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-12 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of the summary of {group_name}, read by `GRP-AGENT`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open the summary of {group_name} and read the address. | Write down the number after `groupId=` as {group_id}. |
| 2 | As `BETA-AGENT`, open `groups-summary.html?groupId=` followed by {group_id} on the host of `TQA-BETA`. | The page says that the group does not exist. Nothing of {group_name} shows: not its name, its partner or its amounts. |
| 3 | Open `groups-passengers.html?groupId=` followed by {group_id}. | No passenger named `Ada Testone`, `Ben Testtwo` or `Passenger 3` to `Passenger 6` is listed. |
| 4 | If `TQA-BETA` happens to hold a group with the number {group_id}, steps 2 and 3 show that group of `TQA-BETA`, which is correct. Note it, and check that what shows is not {group_name}. | Nothing of `TQA-ALPHA` shows. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card, by `GRP-AGENT`.

**Source evidence.** `loadGroupData` in `groups-summary.js` builds an empty group named `Unnamed Group` when the number is unknown, instead of saying so. The data comes from the caller's own tenant database.

---

## TC-18-13 A user of another tenant cannot sign in to this tenant, negative

**Verifies** TO-02 and REQ-NFR-003: each tenant signs in its own users only.

**Test objects.** TO-02, TO-01, TO-10

**Priority.** High

**Uses.** BETA-AGENT, SP-02

**Preconditions.**

1. `BETA-AGENT` has a working sign-in for `TQA-BETA`.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `alpha_address` | literal | The tenant's host of `TQA-ALPHA` with `https://` in front, such as `https://tqa-alpha.vanevski.net/` on the lab. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | In a new private window, open {alpha_address}. | The sign-in page of the realm `tqa-alpha` opens. |
| 2 | Sign in with the user name and password of `BETA-AGENT`. | The realm refuses the sign-in as an unknown user or a wrong password. No page of the admin portal opens. |

**Postconditions.**

1. Close the window.

**Source evidence.** One Keycloak realm per tenant (`TenantInfo.getKcRealm`).

---

## TC-18-14 Endpoints called with another tenant's identifiers change nothing in that tenant, negative

**Verifies** TO-02: a user of one tenant cannot write into another tenant's group by naming its identifier.

**Test objects.** TO-02, TO-10, TO-12

**Priority.** Critical

**Uses.** GRP-AGENT, BETA-AGENT, SP-02, SP-05

**Preconditions.**

1. `GRP-AGENT` made the group {group_name} with SP-05 in `TQA-ALPHA`. It has no passenger.
2. `BETA-AGENT` is signed in on the host of `TQA-BETA`, in a window of their own.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-14 <date of the run>`. |
| `group_id` | produced | Step 1. The number after `groupId=` in the address of the summary of {group_name}, read by `GRP-AGENT`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, open the summary of {group_name} and read the address. | Write down the number after `groupId=` as {group_id}. |
| 2 | As `BETA-AGENT`, in the console, run the first call of this book, then `await tlinq('groups/group/loadExpanded', { session: '', groupId: {group_id} })`. | The answer holds nothing of {group_name}. |
| 3 | Run `await tlinq('groups/pax/write', { session: '', groupId: {group_id}, paxFirstName: 'Test', paxLastName: 'Intruder' })`. | The call fails, or it writes into `TQA-BETA` only. |
| 4 | As `GRP-AGENT`, reload **Group Passengers** of {group_name}. | It shows `No Passengers`. No `Test Intruder` is listed. |

**Postconditions.**

1. The status of {group_name} is set to Cancelled with **Edit** on its card, by `GRP-AGENT`. If step 3 wrote a passenger into `TQA-BETA`, the test lead notes its number for the clean-up of `TQA-BETA`.

**Source evidence.** The tenant comes from the token, and `TenantDataSources` opens the caller's own database, whatever identifier the request carries.

---

## TC-18-15 The hotel lookup offers only the hotels of the user's own tenant

**Verifies** TO-02 and TO-04: a master-data lookup never offers another tenant's records.

**Test objects.** TO-02, TO-04, TO-13

**Priority.** High

**Uses.** ALPHA-ADMIN, GRP-AGENT, BETA-AGENT, SP-02, SP-05

**Preconditions.**

1. `ALPHA-ADMIN` and `GRP-AGENT` are signed in on `TQA-ALPHA`, and `BETA-AGENT` on `TQA-BETA`, each in a window of their own.
2. `GRP-AGENT` made the group {group_name} with SP-05 in `TQA-ALPHA`, and `TQA-BETA` holds `TQA Beta isolation group`.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `group_name` | new | `QA TC-18-15 <date of the run>`. |
| `alpha_hotel` | new | `QA TC-18-15 Hotel <date of the run>`. Its name does not start with `TQA`, so that the other cases' lookups are not disturbed (TB-01, section 5). |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `ALPHA-ADMIN`, on the hotel list of the admin portal, add the hotel {alpha_hotel} with the fewest fields the page requires, and save it. | The hotel is listed. |
| 2 | As `GRP-AGENT`, open **Accommodation** of {group_name}, press **Add Hotel**, and type `QA TC-18-15` in **Hotel**. | The list offers {alpha_hotel}. Press **Cancel**. |
| 3 | As `BETA-AGENT`, open **Accommodation** of `TQA Beta isolation group`, press **Add Hotel**, and type `QA TC-18-15` in **Hotel**. | Nothing is offered. Press **Cancel**. |

**Postconditions.**

1. `ALPHA-ADMIN` deactivates or deletes {alpha_hotel} on the hotel list. The status of {group_name} is set to Cancelled with **Edit** on its card, by `GRP-AGENT`.

**Source evidence.** `hotel/hotelLookup` reads the hotels of the caller's own tenant database.

---

## TC-18-16 Offline tickets of another tenant cannot be assigned, negative

**Verifies** TO-02: a user of one tenant cannot take another tenant's offline tickets by naming their identifiers.

**Test objects.** TO-02, TO-15

**Priority.** High

**Uses.** GRP-AGENT, BETA-AGENT, SP-02, SP-04, SP-05

**Preconditions.**

1. `TQA-ALPHA` holds available tickets of `TQA Aquarium` (SP-04, step 5).
2. `TQA-BETA` holds `TQA Beta isolation group`. `BETA-AGENT` gave it an activity `TQA Desert Safari` with **Has Tickets** ticked.
3. `GRP-AGENT` is signed in on `TQA-ALPHA`, and `BETA-AGENT` on `TQA-BETA`, each in a window of their own.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `alpha_ticket` | produced | Step 1. The `ticketId` of the first available ticket of `TQA Aquarium` in `TQA-ALPHA`. |
| `beta_group_id` | produced | Step 2. The number after `groupId=` in the address of **Group Activities** of `TQA Beta isolation group`. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | As `GRP-AGENT`, in the console, run steps 2 and 4 of SP-12 without its step 5, then `tix[0].ticketId`. | A number shows. Write it down as {alpha_ticket}. Do not assign it. |
| 2 | As `BETA-AGENT`, open **Group Activities** of `TQA Beta isolation group` and read the address. | Write down the number after `groupId=` as {beta_group_id}. |
| 3 | As `BETA-AGENT`, in the console, run the first call of this book, then `const svc = (await tlinq('groups/tripservice/list', { session: '', groupId: {beta_group_id} })).find(s => s.serviceName === 'TQA Desert Safari');` and `await tlinq('offline/sale/assign-group', { session: '', ticketIds: [{alpha_ticket}], tripServiceId: svc.tripServiceId })`. | The call fails, such as with `Ticket not found`, or it assigns a ticket of `TQA-BETA` that happens to have the same number. |
| 4 | As `GRP-AGENT`, run `await tlinq('offline/ticket/read', { session: '', ticketId: {alpha_ticket} })`. | The ticket of `TQA-ALPHA` still has the status `AVAILABLE` and no `tripServiceId`. |

**Postconditions.**

1. If step 3 assigned a ticket of `TQA-BETA`, the test lead notes it for the clean-up of `TQA-BETA`.

**Source evidence.** `OfflineTicketFacade.assignTicketsToGroup` reads each ticket from the caller's own tenant database.
