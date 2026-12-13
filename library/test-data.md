# Test data

This page lists the test accounts that the test cases of TQPro use, with the value of each account on each environment. It holds no password, no token and no mail address. TQPro has no feature flags, so this page has no table of flags.

## Rules

1. Every test tenant has a code that starts with `tqa-`. Its host is `<code>.vanevski.net` on the lab and `<code>.test.perunapps.com` on AWS testing, and its Keycloak realm has the same name as the code. No case uses any other tenant, and the automated runners refuse any other host.
2. No password of a test account passes between people. A tester who needs a user of their own creates it with SP-03 and sets the password from the mail.
3. A value is one of these:
   - `Tenant <id>`: the `tenant_id` of the tenant in the platform database, a UUID.
   - `User <id>`: the identifier of the user in the tenant's Keycloak realm, a UUID.
   - `Not set`: there is no shared value yet. A case that needs it waits until the value is given.
   - `New for each run`: the case makes it.
   - A label, for a staff identity only.
4. Each user holds exactly one TQPro role, so that a case proves what that role may do. The roles are `guest`, `agent`, `manager`, `finance` and `admin`.
5. Test tenants hold invented data only. No customer data goes into them, because the automated runners send what they see to the model providers.

## Test accounts: platform

| Name | Kind | Role | Belongs to | Purpose | Lab | AWS testing | How it is made | Who makes it |
|---|---|---|---|---|---|---|---|---|
| `TQA-ALPHA` | tenant | | | The main test tenant, code `tqa-alpha`, with the groups master data of SP-04. Most cases run in it. | Not set | Not set | SP-01 with the code `tqa-alpha`, then SP-04. | The administrator of the environment, then the test lead. |
| `TQA-BETA` | tenant | | | A second test tenant, code `tqa-beta`, for the checks of tenant isolation. It holds one group of its own, `TQA Beta isolation group`, and master data of its own in its CRM. | Not set | Not set | SP-01 with the code `tqa-beta`, then SP-04. `BETA-AGENT` makes the group with SP-05. | The administrator of the environment, then the test lead. |
| `ALPHA-ADMIN` | user | admin | `TQA-ALPHA` | The first administrator of `TQA-ALPHA`. Creates the other users with SP-03 and keeps the master data. It also serves as the admin role in the groups cases. | Not set | Not set | Made by SP-01, from the mail to the administrator's mailbox. | The test lead. |
| `BETA-ADMIN` | user | admin | `TQA-BETA` | The first administrator of `TQA-BETA`. Creates the other users of that tenant with SP-03. | Not set | Not set | Made by SP-01, from the mail to the administrator's mailbox. | The test lead. |
| `PLATFORM-ADMIN` | staff | | | A platform administrator of the environment, in the Keycloak `master` realm, who runs SP-01. | Your own platform administrator account | Your own platform administrator account | A user of the `master` realm with the platform role `platform-admin`. | The administrator of the environment. |

## Test accounts: groups

| Name | Kind | Role | Belongs to | Purpose | Lab | AWS testing | How it is made | Who makes it |
|---|---|---|---|---|---|---|---|---|
| `GRP-AGENT` | user | agent | `TQA-ALPHA` | The main person of the groups cases. Makes and edits groups, passengers, bookings, rooms, activities and transport. | Not set | Not set | `ALPHA-ADMIN` runs SP-03 with the role `agent`. | The test lead. |
| `GRP-AGENT-2` | user | agent | `TQA-ALPHA` | A second agent of the same tenant. Checks that an agent may edit any group of the tenant, also one that another agent made, and two people editing one group. | Not set | Not set | `ALPHA-ADMIN` runs SP-03 with the role `agent`. | The test lead. |
| `GRP-MANAGER` | user | manager | `TQA-ALPHA` | A user with the role `manager` only. A manager manages groups as an agent does. | Not set | Not set | `ALPHA-ADMIN` runs SP-03 with the role `manager`. | The test lead. |
| `GRP-FINANCE` | user | finance | `TQA-ALPHA` | A user with the role `finance` only. Checks that the groups pages and endpoints refuse it. Finance gets its own set of endpoints later. | Not set | Not set | `ALPHA-ADMIN` runs SP-03 with the role `finance`. | The test lead. |
| `GRP-GUEST` | user | guest | `TQA-ALPHA` | A user with the role `guest` only. Checks that the groups pages and endpoints refuse it. | Not set | Not set | `ALPHA-ADMIN` runs SP-03 with the role `guest`. | The test lead. |
| `BETA-AGENT` | user | agent | `TQA-BETA` | The agent of the second tenant. Makes the group of `TQA-BETA`, and checks from that side that nothing of `TQA-ALPHA` shows. | Not set | Not set | `BETA-ADMIN` runs SP-03 with the role `agent`. | The test lead. |
