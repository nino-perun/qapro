# 19. The target profile

Copy this file into the repository of the new portal as `target-profile.md` and fill in every row. The agent reads it before it writes code. A row the owner cannot answer yet gets the value the agent proposes, marked **Assumption**, and an open item.

The column Default gives the value of the reference. Keep it where it suits.

## 1. The portal

| Item | Default | Value |
|---|---|---|
| Name of the portal on the pages | QA Portal | |
| Short name in code, settings prefix | `qa`, `QA_` | |
| Public address | `https://qa.<company domain>` | |
| Company that owns the target | - | |
| Look: the internal tool whose style sheet the pages copy | - | |
| Logo and fonts, with their licences | - | |
| Time zone shown | UTC | |
| Language of the pages | English | |

## 2. The target application

| Item | Default | Value |
|---|---|---|
| Name of the target | - | |
| What a tenant is called on the pages | Tenant | |
| What a user is called on the pages | User | |
| Roles of a user in a tenant, keys and labels | `owner`, `manager`, `member` | |
| Build components, keys and labels | `api` API build, `app` app build | |
| Release pattern | `^\d\d\.\d\d$`, such as 26.12 | |
| Change ticket pattern | `^(FEAT\|MAINT)-\d+$` | |
| Object kinds the adapter searches, as written after `object:` in a case | `draft`, `post` | |
| Has feature flags | Yes | |
| Flag availability values and what each means for a tenant | `default_on`, `default_on_new`, `on_request`, `internal` | |
| The function in the target that decides a flag | - | |
| The table of the test account registry | - | |
| Repository and branches of the target | - | |

## 3. Environments

One row for each environment. Production only with the owner's written acceptance.

| Key | Label | Words | Tracker value | Deployed state | Base URL | Reachable | Who tests there |
|---|---|---|---|---|---|---|---|
| `lab` | Lab | the lab | Lab | Deployed in dev | | No | Developers |
| `development` | Development | development | DEV | Deployed in dev | | Yes | Everyone |
| `user_acceptance` | User acceptance | user acceptance | UAT | Deployed in uat | | Yes | Everyone |

## 4. The library

| Item | Default | Value |
|---|---|---|
| Library repository and branch | - | |
| Library folder | - | |
| Collections, keys, labels and folders | - | |
| Catalogue file names | `test-objects.md`, `shared-procedures.md`, `test-data.md` | |
| Book key pattern | `TB-\d+` | |
| Case key pattern | `TC-\d+-\d+[a-z]?` | |
| Test object key pattern | `TO-\d\d` | |
| Shared procedure key pattern | `SP-\d\d` | |
| Test account name pattern | `[A-Z][A-Z0-9-]*` | |
| Title word of a conventions book | Conventions | |
| Priorities, in order | Critical, High, Normal, Low | |
| Citation file extensions | `vue`, `js`, `ts`, `md`, `py`, `php`, `sql` | |
| Accept two-column Test data tables of old books | No | |
| Books location, prefix name | `s3://<build bucket>/qa-books/`, `qa-books` | |
| Copy bounds | 2 MB for a file, 30 MB for a copy | |

## 5. Capabilities

| Key | Label | Privileged, internal members only | Default |
|---|---|---|---|
| `browser` | A browser | No | Always present |
| `database` | A database session | Yes | |
| `server` | A session on a server | Yes | |
| `staff` | A staff session of the admin console | No | |
| `api` | API calls with a tool | No | |

## 6. People and access

| Item | Default | Value |
|---|---|---|
| Identity provider and realm | Keycloak, a realm shared with internal tools | |
| Client id | `qa` | |
| Realm roles | `qa-admin`, `qa-lead`, `qa-tester`, `qa-viewer` | |
| Groups that give them | `qa-admins`, `qa-leads`, `qa-testers`, `qa-viewers` | |
| Internal group | - | |
| Second factor | Required, one-time code | |
| Who creates member accounts | The identity provider's administrator | |
| Invitation expiry | 72 hours | |
| First test lead | - | |
| Single sign-on for internal members, phase 3 | - | |

## 7. YouTrack

| Item | Default | Value |
|---|---|---|
| YouTrack address | - | |
| QA project name and short key | - | |
| QA project internal id | - | |
| Project of production defects, for the subsystem values | - | |
| Subsystem values | - | |
| Ticket types | Bug, Cosmetics, Usability Problem, Performance Problem, Exception, Wrong test case | |
| Ticket priorities, highest first | Show-stopper, Critical, Major, Normal, Minor | |
| Case priority to ticket priority | Critical → Critical, High → Major, Normal → Normal, Low → Minor | |
| Priorities that fail the exit criterion | Show-stopper, Critical | |
| States, and which are resolved | As [10-ticketing](10-ticketing.md) | |
| Service account login | - | |
| Triage person login | - | |
| Project of change tickets | - | |

## 8. Limits and times

| Item | Default | Value |
|---|---|---|
| Evidence file limit | 50 MB | |
| Files per step | 20 | |
| What the tester saw, note | 4,000 and 2,000 characters | |
| Signed link lifetime | 5 minutes | |
| Session: absolute, idle, role re-check | 8 hours, 20 minutes, 10 minutes | |
| Provider's session idle timeout | 30 minutes | |
| Tab heartbeat and release | 30 and 90 seconds | |
| Step time cap for one save | 3,600 seconds | |
| Flag sweep, Prepare read, sweep read | 15 minutes, 3 seconds, 10 seconds | |
| Ticket sweep, batch, recent window, full read | 5 minutes, 50 keys, 30 days, daily | |
| Search: text length, rows | 2 to 100 characters, 20 rows | |
| Report period | 30 days | |
| Evidence archive after | 365 days | |

## 9. Hosting

| Item | Default | Value |
|---|---|---|
| Cloud and region | - | |
| Language and framework | Python and FastAPI | |
| Database engine and host | PostgreSQL on the shared database host | |
| Box size and operating system | 2 vCPU, 2 GB, 20 GB, Ubuntu LTS | |
| Network of the box | The internal tools network, no public address | |
| Edge and gateway | - | |
| Secret store and secret name | - | |
| Evidence bucket | - | |
| Build bucket and artefact prefix | - | |
| Build server | - | |
| Remote command method for deployment | - | |
| Lab box | - | |
| Infrastructure repository | - | |
| Infrastructure owner | - | |

## 10. Notifications **[Designed]**

| Item | Default | Value |
|---|---|---|
| Chat service | Slack | |
| Chat application and token owner | The owner | |
