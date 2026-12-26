# Target profile: TQPro

This is [19-target-profile-template](../spec/19-target-profile-template.md) filled in for TQPro. Read it together with [spec-changes](spec-changes.md). That file lists every requirement of the specification that this target drops, replaces, changes or adds. Where the two files touch the same point, the changes file gives the rule and this file gives the value.

Status: draft of 2026-12-06. Each value is one of:

- **Decided**: the owner decided it.
- **Fact**: read from the TQPro repository or the lab.
- **Assumption**: proposed by the agent and not yet confirmed. The owner accepts or changes these during review. None of them blocks the start.

When the portal repository exists, copy this file into it as `target-profile.md`.

## 1. The portal

| Item | Default | Value |
|---|---|---|
| Name of the portal on the pages | QA Portal | QAPro. **Decided** |
| Short name in code, settings prefix | `qa`, `QA_` | `qapro`, `QAPRO_` |
| Public address | `https://qa.<company domain>` | `https://qapro.perunapps.com`. **Decided** |
| Company that owns the target | - | Perun Consulting Services FZ LLE. **Fact** (copyright headers of the source) |
| Look: the internal tool whose style sheet the pages copy | - | The TQPro admin portal `tqweb-adm`: `doc/design-system/tq-tokens.css`, `tq-components.md` and `tq-templates.md`, on Bootstrap 5.3. The portal copies the tokens and the component markup, and shares no code with `tqweb-adm` (UX-051). **Assumption** |
| Logo and fonts, with their licences | - | The TQPro logo from `tqweb-adm`. The design system defines no font variables, so the pages use Bootstrap's system font stack, which needs no licence. **Assumption** |
| Time zone shown | UTC | UTC. **Assumption** |
| Language of the pages | English | English. **Assumption** |

## 2. The target application

| Item | Default | Value |
|---|---|---|
| Name of the target | - | TQPro (TourLinq Professional) |
| What a tenant is called on the pages | Tenant | Tenant. **Fact** (TQPro's platform pages and API call it so) |
| What a user is called on the pages | User | User |
| Roles of a user in a tenant, keys and labels | `owner`, `manager`, `member` | `guest` Guest, `agent` Agent, `manager` Manager, `finance` Finance, `admin` Administrator. **Fact** (`KeycloakRealmProvisioner.REALM_ROLES`). There is also the platform role `platform-admin`, held in the Keycloak `master` realm and outside any tenant. |
| Build components, keys and labels | `api` API build, `app` app build | `api` API build (`/var/tqpro/api-NNN`) and `adm` Admin portal build (`tqweb-adm`, `release-NNN`). **Decided**. Each environment reports both itself; see section 11.1. |
| Release pattern | `^\d\d\.\d\d$`, such as 26.12 | None for now. TQPro has build numbers only, so the field Release of a run is hidden until a pattern is set. **Decided** (no releases yet); the effect is described in spec-changes, section 6. |
| Change ticket pattern | `^(FEAT\|MAINT)-\d+$` | `^(TQ\|TLINQ)-\d+$`. **Fact** (owner, 2026-12-26): `TQ-NNN` is the YouTrack project TripQlub, the multi-tenant SaaS version under test; `TLINQ-NNN` is the current live single-tenant version. |
| Object kinds the adapter searches, as written after `object:` in a case | `draft`, `post` | `tenant`, `user`, `customer`, `booking`. **Assumption**. There is no adapter in phase 1, so testers type these values by hand from the catalogue. The checker still validates the kinds. |
| Has feature flags | Yes | No. **Fact**. Every flag requirement is dropped (spec-changes, section 3). |
| Flag availability values and what each means for a tenant | `default_on`, `default_on_new`, `on_request`, `internal` | Not applicable. |
| The function in the target that decides a flag | - | Not applicable. |
| The table of the test account registry | - | None in phase 1. Test tenants are recognised by the `tqa-` prefix of their code and host (section 3). When the adapter comes, a table `qa_test_tenant` in the platform database is added. **Assumption** (spec-changes, section 4) |
| Repository and branches of the target | - | `nino-perun/tqpro` on GitHub. The lab deploys from `dev`, and `master` is the main branch. **Fact** |

## 3. Environments

Production is never an environment of the portal (ENV-003). Neither environment has an adapter in phase 1, so in the template's sense both are unreachable. The portal still reads the builds of both (section 11.1).

| Key | Label | Words | Tracker value | Deployed state | Base URL | Reachable | Who tests there |
|---|---|---|---|---|---|---|---|
| `lab` | Lab | the lab | Lab | Deployed in lab | `https://tqa-<name>.vanevski.net`. Reached over Tailscale. | No (no adapter). Builds are read. | The automated runners (agent sweeps, the API suite, later Playwright scripts), and developers |
| `aws_test` | AWS testing | AWS testing | AWS Testing | Deployed in AWS-T | `https://tqa-<name>.test.perunapps.com`, with a wildcard record `*.test.perunapps.com` that points to the test plant's gateway. **Decided** | No (no adapter). Builds are read. | Manual testers |

**Decided**: both environments, and the cycle of [spec-changes](spec-changes.md), section 7. Multi-tenancy runs on both, with no functional difference.

**Decided**: every tenant made for QA has a tenant code that starts with `tqa-`, such as `tqa-alpha`. Its host, and its Keycloak realm, carry the same name. The prefix matches the YouTrack project key `TQA`.

**Decided**: the tenants of AWS testing live under `perunapps.com`, because the internal Route53 zones are not reachable from outside. Production tenants stay on `tourlinq.com`. TQPro takes the tenant code from the leftmost label of the host (`TenantResolver.codeFromHost`), and `tenant-provision.sh` builds the host as `<code>.<platform.domain>` and needs the DNS record to exist before it starts. So a sub-zone works without code changes, and a wildcard record removes the DNS step for every test tenant. The prefix marks the tenant as test-only on sight, and the runners may sign in only to `tqa-` hosts (spec-changes, AUT-009).

## 4. The library

| Item | Default | Value |
|---|---|---|
| Library repository and branch | - | The portal's own repository `qapro`, which holds the portal's code, its documents and the books; branch `main`. **Decided** on 2026-12-13, in place of a separate `tqpro-qa` repository. The GitHub address, `nino-perun/qapro`, is an **Assumption**. |
| Library folder | - | `library/`. The automated API suite sits beside it, in `api-suite/`. **Assumption** |
| Collections, keys, labels and folders | - | One collection for each feature area of `doc/features/`. **Assumption**, to be settled in Phase 0, slice 0.1: `platform` Platform and tenants, `booking` Booking, `cruise` Cruise, `tripmaker` Trip maker, `tripoffer` Trip offers, `hotel` Hotel, `flight` Flight search, `activities` Activities, `visa` Visa, `offline-tickets` Offline tickets, `ticketing` Ticketing, `groups` Groups, `marketing` Marketing. Each collection's folder is its key. |
| Catalogue file names | `test-objects.md`, `shared-procedures.md`, `test-data.md` | The defaults |
| Book key pattern | `TB-\d+` | The default |
| Case key pattern | `TC-\d+-\d+[a-z]?` | The default |
| Test object key pattern | `TO-\d\d` | The default |
| Shared procedure key pattern | `SP-\d\d` | The default |
| Test account name pattern | `[A-Z][A-Z0-9-]*` | The default |
| Title word of a conventions book | Conventions | The default |
| Priorities, in order | Critical, High, Normal, Low | The default |
| Citation file extensions | `vue`, `js`, `ts`, `md`, `py`, `php`, `sql` | `java`, `js`, `html`, `css`, `xml`, `properties`, `sql`, `md`, `py`. **Assumption** |
| Accept two-column Test data tables of old books | No | No. The books are written new from the old documents (section 12). |
| Books location, prefix name | `s3://<build bucket>/qa-books/`, `qa-books` | Production: `s3://<build bucket>/qa-books/`, with the bucket of section 9. Lab: the same prefix in the bucket `perun-qapro-builds` of the lab's Garage, filled by the copy script by hand (OPS-030). **Assumption** |
| Copy bounds | 2 MB for a file, 30 MB for a copy | The defaults |

## 5. Capabilities

There are no external members (spec-changes, section 2), so no capability is privileged. The capabilities only tell the tester what a case needs.

| Key | Label | Privileged, internal members only | Default |
|---|---|---|---|
| `browser` | A browser | No | Always present |
| `tenant_admin` | A signed-in session of the admin portal as a tenant administrator | No | |
| `platform_admin` | A platform administrator session (Keycloak `master` realm) | No | |
| `database` | A database session on the tenant or platform database | No | |
| `server` | A shell on an API or web host, for logs and files | No | |
| `api` | API calls with a tool | No | |
| `mail` | A mailbox that receives the tenant's mail | No | |
| `whatsapp` | A phone with WhatsApp on a test number | No | |
| `crm` | A session in the test CRM (Odoo) | No | |

**Assumption**: the keys beyond `browser`, `database`, `server` and `api` come from TQPro's flows. Phase 0, slice 0.1 confirms them from the shared procedures.

## 6. People and access

| Item | Default | Value |
|---|---|---|
| Identity provider and realm | Keycloak, a realm shared with internal tools | **Decided**. Lab portal: the lab Keycloak `https://auth.vanevski.net`, realm `qapro`, which belongs to the portal alone. Production portal: a Keycloak of its own at `https://qa-auth.perunapps.com`, realm `qapro`, imported from the same realm file. It runs as a container on the portal box, with its database `qapro_keycloak` on `pgdb01.dev`. **Decided** |
| Client id | `qa` | `qapro` |
| Realm roles | `qa-admin`, `qa-lead`, `qa-tester`, `qa-viewer` | The defaults |
| Groups that give them | `qa-admins`, `qa-leads`, `qa-testers`, `qa-viewers` | The defaults |
| Internal group | - | None. Every member counts as internal (spec-changes, section 2). |
| Second factor | Required, one-time code | Required, one-time code. The production portal is reachable from the internet. |
| Who creates member accounts | The identity provider's administrator | The owner, as administrator of the `qapro` realm |
| Invitation expiry | 72 hours | The default |
| First test lead | - | The owner |
| Single sign-on for internal members, phase 3 | - | None |

The robot member that the automated runners post as is described in section 11.3.

## 7. YouTrack

| Item | Default | Value |
|---|---|---|
| YouTrack address | - | `https://track.perunapps.com`. **Fact** |
| QA project name and short key | - | Production portal: "TQPro QA", key `TQA`. Lab portal: the separate test project, key `TQAT`. **Decided** |
| QA project internal id | - | `TQAT`: `0-3` (read 2026-12-26). `TQA`: read once it exists. |
| Project of production defects, for the subsystem values | - | `TQ` (TripQlub), which has a Subsystem field. **Fact** (owner, 2026-12-26; this row said `TLINQ` until then) |
| Subsystem values | - | The values of the Subsystem field of `TQ`, read by the portal. `TQAT` holds a copy of them (2026-12-26). The values the books use, listed next, were all found in that copy on 2026-12-26. `TQ` also holds older names (Odoo Plugin, Rayna Act Plugin, API Server, Web Frontend, Amadeus Plugin, Base Client, NTS Plugin) and Payment GW. They are TQPro's components, not product features: `tqpro-api`, `tqpro-app` and `tqpro-common`; the plugins `tq-odoo`, `tq-rayna`, `tq-gglbl`, `tq-tiqets`, `tq-gflights` and `tq-whatsapp`; and the portals `web-adm`, `web-b2b` and `web-pub`. **Fact** (owner, 2026-12-07) |
| Ticket types | Bug, Cosmetics, Usability Problem, Performance Problem, Exception, Wrong test case | Bug, Cosmetics, Usability Improvement, Performance Improvement, Exception, Wrong test case: the names in YouTrack. **Decided** (owner, 2026-12-26). The type set of the QA projects also holds Feature, Task, Epic, Security Update and Remove Feature, which the portal never proposes. |
| Ticket priorities, highest first | Show-stopper, Critical, Major, Normal, Minor | The defaults |
| Case priority to ticket priority | Critical → Critical, High → Major, Normal → Normal, Low → Minor | The defaults |
| Priorities that fail the exit criterion | Show-stopper, Critical | The defaults |
| States, and which are resolved | As [10-ticketing](../spec/10-ticketing.md) | As chapter 10, with two deployed states, *Deployed in lab* and *Deployed in AWS-T*, in place of one (spec-changes, section 7). |
| Service account login | - | `qapro-bot`, one for each project. **Assumption** |
| Triage person login | - | `nvanevski`, the owner (setting `QA_YOUTRACK_ASSIGNEE`). **Decided** (owner, 2026-12-26). `perunyt` is another account and never the triage person. |
| Project of change tickets | - | `TQ` (TripQlub) for the version under test. `TLINQ` holds the tickets of the live single-tenant version. **Fact** (owner, 2026-12-26) |

## 8. Limits and times

| Item | Default | Value |
|---|---|---|
| Evidence file limit | 50 MB | The default |
| Files per step | 20 | The default |
| What the tester saw, note | 4,000 and 2,000 characters | The defaults |
| Signed link lifetime | 5 minutes | The default |
| Session: absolute, idle, role re-check | 8 hours, 20 minutes, 10 minutes | The defaults |
| Provider's session idle timeout | 30 minutes | 30 minutes, set in the `qapro` realm on both Keycloaks |
| Tab heartbeat and release | 30 and 90 seconds | The defaults |
| Step time cap for one save | 3,600 seconds | The default |
| Flag sweep, Prepare read, sweep read | 15 minutes, 3 seconds, 10 seconds | Not applicable: no flags. The build read takes its place: every 60 seconds, with a timeout of 5 seconds (section 11.1). |
| Ticket sweep, batch, recent window, full read | 5 minutes, 50 keys, 30 days, daily | The defaults |
| Search: text length, rows | 2 to 100 characters, 20 rows | The defaults |
| Report period | 30 days | The default |
| Evidence archive after | 365 days | The default |

## 9. Hosting

| Item | Default | Value |
|---|---|---|
| Cloud and region | - | AWS, `ap-south-1`. **Decided** |
| Language and framework | Python and FastAPI | Python 3.14 and FastAPI. **Decided** |
| Database engine and host | PostgreSQL on the shared database host | PostgreSQL on the test plant's database host `pgdb01.dev.perunapps.com`, beside the TeamCity database. Two databases, `qapro` and `qapro_keycloak`. PostgreSQL 16, the version on that host. **Fact** (version), **Decided** (host). The lab portal's database `qapro` is on the lab's database host `dev-db03`, beside the TQPro lab databases, which runs PostgreSQL 16 only (**Fact**, owner, 2026-12-22). The lab needs no `qapro_keycloak`: it signs in through `auth.vanevski.net`. Roles (OPS-011, DM-002): `qapro_owner` owns the database and the tables and runs the migrations; `qapro_app` is the portal's application role, with CONNECT on `qapro` and only the grants the migrations give it. Both log in, neither is a superuser or may create databases or roles, and the owner sets their passwords at a prompt. Created on `dev-db03` on 2026-12-22, without passwords; CONNECT is revoked from PUBLIC and the schema `public` is closed. Production uses the same role names on `pgdb01.dev`, with `qapro_keycloak` owned by a role of its own. **Decided** for the lab, **Assumption** for production. |
| Box size and operating system | 2 vCPU, 2 GB, 20 GB, Ubuntu LTS | 2 vCPU, 4 GB, 20 GB encrypted disk, Ubuntu 26.04. The extra memory is for the Keycloak container. **Assumption** |
| Network of the box | The internal tools network, no public address | The VPC of the TQPro test plant, on a private subnet with no public address. No route of any kind leads to the production VPC. **Decided** |
| Edge and gateway | - | The test plant's gateway `gw01.dev.perunapps.com`, which terminates TLS with certbot. It holds a server block for the portal and one for the portal's Keycloak. **Assumption** |
| Secret store and secret name | - | AWS Secrets Manager, secret `qapro/production`. **Assumption** |
| Evidence bucket | - | `perun-qapro-evidence`, in `ap-south-1`. **Assumption** |
| Build bucket and artefact prefix | - | `perun-qapro-builds`, with the prefixes `qapro/` for the portal's artefacts, `qa-books/` for the copies of the library and `qapro-backup/` for database dumps. **Assumption** |
| Build server | - | TeamCity, the same server as TQPro's, with the test-plant build agent `cid01.dev.perunapps.com`. The production agent of TQPro is never used. **Decided** |
| Remote command method for deployment | - | SSH from the test-plant TeamCity agent with a deploy key, as TQPro is deployed. **Decided** |
| Lab box | - | A VM on `pmx03`, built by the owner (**Decided**). Named `dev-qa2` (**Decided** 2026-12-22, spelling of 2026-12-25), at `192.168.88.81`, CPU type `host`: `dev-qa01` (VM 117) runs the original QA tool of Someli. 2 vCPU, 4 GB, 40 GB, Ubuntu 26.04, with a Garage container (v2.6.0, single node, **Decided** 2026-12-26) set up by `scripts/qapro/lab/garage/garage-setup.sh` in TQPro: S3 API on `127.0.0.1:3900`, admin API and web admin on `127.0.0.1:3903`; buckets `perun-qapro-evidence` and `perun-qapro-builds`; keys `qapro-portal` (read and write on evidence, read on builds) and `qapro-books` (read and write on builds), in root-only files under `/etc/qapro/garage/keys/`. No mail catcher: the realm `qapro` sends its mail through Zoho (`smtp.zoho.com`, port 587, STARTTLS) as `odoo@peruntours.com`, with an app-specific password of its own that the owner enters in the Keycloak console (**Decided** 2026-12-26). Its database is on `dev-db03` (section 9, database row), as production's is on `pgdb01.dev`. **Decided** 2026-12-22. Sign-in uses the realm `qapro` on `auth.vanevski.net`, created on 2026-12-26 from `scripts/qapro/keycloak/` in TQPro. The lab portal's address is `https://qapro.vanevski.net` (**Decided** 2026-12-26); the client `qapro` accepts only `https://qapro.vanevski.net/auth/callback` as its redirect. Rehearsals and throwaway test databases run on disposable VMs on `pmx01` (VMID 901 and above). |
| Infrastructure repository | - | `perun-infra`, the project-wide repository, in a folder `qapro/`. It does not exist yet. Until it does, `scripts/qapro/` in the TQPro repository, beside `scripts/db`, `scripts/lab` and `scripts/platform`; it moves with them. Never in the portal's repository (OPS-027). **Decided** |
| Infrastructure owner | - | The owner |

## 10. Notifications **[Designed]**

| Item | Default | Value |
|---|---|---|
| Chat service | Slack | None in phases 1 and 2 |
| Chat application and token owner | The owner | Not applicable |

## 11. TQPro additions

The template has no rows for these, so they are written out here. Their rules are in [spec-changes](spec-changes.md).

### 11.1 Build source

| Item | Value |
|---|---|
| Where a build is recorded | Each deployment writes `build-info.json` beside the code: `{"component", "build", "commit", "built_at"}`. **Decided** |
| API | The file lives in `/var/tqpro/api-NNN/`. A new endpoint, `POST /tlinq-api/system/build`, returns it. The endpoint answers only when `expose-build-info=true` is set in `tlinqapi.properties`, which is the case on the lab and AWS testing and never on production. It is a separate endpoint and not a field of `system/health`, so a read once a minute does not probe every tenant database. |
| Admin portal | The file lives in the release folder of `tqweb-adm` and is served as `/build-info.json` by the web host that serves the admin portal. |
| Where the portal reads | Each environment's own address: the lab over Tailscale, AWS testing over the private network. |
| Interval and timeout | Every 60 seconds, 5 seconds per read |
| What is recorded | Build number and commit. No TeamCity links. **Decided** |
| A precondition in TQPro | The file names of the `tqweb-adm` assets change with each build (cache-busting), so a tester's browser does not keep running older JavaScript. |

### 11.2 Network of the portal

| Item | Value |
|---|---|
| Production portal | The VPC of the AWS test plant. No path to TQPro production: no peering, no transit gateway route, no shared security group. **Decided** |
| Outbound from the portal box | AWS testing (API and web hosts), `track.perunapps.com`, S3 through a VPC endpoint, Secrets Manager, Tailscale, and the TeamCity server if the deployment needs it |
| Tailscale | A daemon on the portal box. The tailnet ACL lets the portal reach only the lab hosts it needs: the gateway `dev-gw01` for `*.vanevski.net`, and `auth.vanevski.net`. It never reaches the Proxmox hosts or any other lab machine. **Assumption** on the exact list |
| Names and TLS | Split DNS or host entries for `*.vanevski.net` on the portal box, and trust of the lab step-ca root where a lab certificate comes from step-ca |

### 11.3 Automated runners

| Item | Value |
|---|---|
| Where they run | The lab only (**Decided**), on a runner VM on `pmx01` (VMID 901 and above). The runner VM holds no keys to other hosts. |
| Agent sweep | OpenCode Go 2.4.5 with DeepSeek V4.1 Flash 1017 or Kimi K3.1 Pro, and Playwright MCP on headless Chromium. One `opencode run` for each case. The runner's own reviewed configuration allows `playwright_*` and denies the shell. **Decided** (tool and models) |
| Scripted suites | The API suite in `api-suite/` of the `qapro` repository, and later the Playwright scripts. **Decided** (location) |
| How results reach the portal | The results API of spec-changes, section 9, with one token for each runner. Until that API exists, results are files in the `qapro` repository. |
| Robot member | `lab-runner`, with the role tester. It may execute only on runs of the environment `lab`, and it never opens a ticket. |
| Tenants it may use | Only tenants whose code starts with `tqa-` (AUT-009) |
| Exit criteria | Runs executed by the robot count toward the lab gate only. Criterion 3 (no open ticket) is off by default for them. **Decided** |
| Test data | Test tenants with invented data. No customer data goes to the model providers. |

## 12. The library: order of work and the documents to replace

The books are produced in three waves (**Decided**; [plan](plan.md), section 3):

| Wave | Scope | Sources |
|---|---|---|
| 1 (pilot) | Inbound groups | `doc/features/groups/requirements.md` and `implementation.md`. The books are written new, because there are no test cases to convert. |
| 2 | Outbound groups | `doc/features/groups/outbound-use-cases.md` and `outbound-plan.md`, written new |
| 3 | Every other feature | Converted from the documents below where they exist, and written new from the feature documents where they don't |

### Documents to replace

These documents become deprecated once Phase 0 has rewritten their cases as books (**Decided**):

| Document | Kind |
|---|---|
| `doc/features/booking/test-cases.md` | Markdown, Objective / Steps / Expected results |
| `doc/features/tripmaker/test-cases.md` | The same |
| `doc/features/cruise/test-cases.md` | The same |
| `doc/features/cruise/uat-test-cases.md` | The same |
| `doc/features/tripmaker/uat-testbook.xlsx` | UAT test book |
| `doc/features/cruise/uat-testbook.xlsx` | UAT test book |

Cases that only call the API move to the automated API suite and do not become books (**Decided**).

## 13. Open items

None. Every row has a decided value, a fact or a marked assumption.

## 14. To set up before the portal goes live

| No. | What | Needed by |
|---|---|---|
| 1 | An automated backup of `pgdb01.dev`. It covers TeamCity, the TQPro test database and the CRM as well as the portal. Until it exists, the nightly `pg_dump` of OPS-015 protects the portal's two databases. | Before the first real run on the production portal |
| 2 | The repository `perun-infra`. Until it exists, `scripts/qapro/` in the TQPro repository. | Before slice 11; the interim place serves until then |
| 3 | The wildcard record `*.test.perunapps.com` and `platform.domain=test.perunapps.com` on AWS testing (spec-changes, T6) | Before the first AWS run |
| 4 | The YouTrack projects `TQA` and `TQAT`, their service accounts and a test ticket each | Delivery step C |
| 5 | The lab VM on `pmx03` | Delivery step D |
