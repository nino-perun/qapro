# QAPro: development plan

Status: 2026-12-06. Read this with [target-profile](target-profile.md), which gives the values, and [spec-changes](spec-changes.md), which gives the rules. The slice numbers are those of [18-delivery-plan](../spec/18-delivery-plan.md), as changed in spec-changes, section 13.

## 1. Shape

```
Preparation ─┬─ Phase 0: books (library/), in three waves ┐
             ├─ Phase 1: portal on the lab (slices 1–10R) ──┼─ Slice 11: AWS production ─ Go-live ─ Phase 2
             └─ TQPro changes (T1–T7) ───────────────────────┘
```

The books and the portal are built side by side. They meet first at slice 2 (import), which uses the pilot books of Phase 0, wave 1.

Each dependency carries a tag:

| Tag | Meaning |
|---|---|
| **[INFRA]** | AWS, network, DNS or database work |
| **[LAB]** | Proxmox or lab hosts |
| **[YT]** | YouTrack setup |
| **[TQPro]** | A change in the TQPro repository |
| **[OWNER]** | A decision or review by the owner |
| **[EXT]** | Work outside this project |

## 2. Preparation (delivery steps A–E)

| Step | What | Depends on |
|---|---|---|
| A | The target profile and the list of spec changes | Done |
| B | The repository `qapro`, with branches `dev` and `main`. It holds the portal's code, its documents and the books (decided 2026-12-13, in place of a separate `tqpro-qa`). | Done. Local since 2026-12-13; the GitHub repository `nino-perun/qapro` was created on 2026-12-26. |
| C | The YouTrack projects `TQA` and `TQAT`, a service account for each, and a test ticket in each that proves every field ([youtrack-setup](youtrack-setup.md)) | `TQAT` done on 2026-12-26: service account `qapro-test-bot`, proved by the test ticket `TQAT-1`. **[YT]**: `TQA` before slice 11. |
| D | The lab VM on `pmx03` (2 vCPU, 4 GB, 40 GB), with Garage as the S3 store; the database `qapro` and its roles on `dev-db03` (PostgreSQL 16); the realm `qapro` on `auth.vanevski.net` | Partly done. The VM `dev-qa2` is built (2026-12-25). The database and its roles exist on `dev-db03` (2026-12-22). The realm `qapro` was created on `auth.vanevski.net` on 2026-12-26 by the realm script, after two rehearsals on throwaway Keycloak containers. The passwords of `qapro_owner` and `qapro_app` and the DHCP reservation for `.81` are done (2026-12-26). The realm's mail server (Zoho, decision 24), the owner's account `nvanevski` in `qa-admins` and `qa-leads`, and the DNS name `qapro.vanevski.net` are done (2026-12-26). The gateway `dev-gw01` serves `https://qapro.vanevski.net` with a lab CA certificate and forwards to nginx on `dev-qa2` port 80; it answers 502 until the portal is deployed. Garage (decision 25) runs on the VM since 2026-12-26: the setup script passed two rehearsals, then the owner ran it (it makes the store's secrets) and all its checks passed. |
| E | Static mockups of the main pages, in the look of `tqweb-adm` | Done. Version 1 in [`docs/mockups/index.html`](../mockups/index.html), 24 screens for a manual run (the scope of milestone M3), accepted by the owner on 2026-12-27, with the top bar for each role and the ticket panel as drawn. Open for deployment: the portal's Inter must include the extended Latin set, so that names such as Kovač and Ilić do not fall back to another font. |

🏁 **M1: foundations ready.** The repositories, the YouTrack projects, the lab VM and the realm exist.

## 3. Phase 0: the books (`library/`)

Phase 0 runs in three waves. Inbound groups is the pilot. It proves the format, the catalogue and the way books are written before the work is scaled up.

Unlike the old test-case documents, groups has no test cases to convert. Its books are **written** from the feature documents and checked against the pages of `tqweb-adm`. Each case cites its requirement or use case as source evidence.

### 3.1 The slices of each wave

Each wave runs the slices of the specification for its own scope:

| Slice | What |
|---|---|
| 0.1 | The catalogue entries of the wave: test objects, shared procedures and test accounts. Wave 1 also creates the three catalogue files and the conventions book. |
| 0.2 | The checker script. Built in wave 1 only, then reused. |
| 0.3 | Tag every case with its test objects, priority and uses. Agents propose the tags on a review sheet, and the test lead reviews the sheet. |
| 0.4 | Placeholders and the Test data tables. Test accounts use `tqa-` tenants, with a value for each environment. |
| 0.5 | Copy the books to the books location. In wave 1 this is the copy script to the lab's Garage. The TeamCity build that copies to S3 is set up before slice 11. |

Cases that only call the API go to `api-suite/` in each wave and do not become books.

### 3.2 Wave 1: inbound groups (pilot)

| Item | Value |
|---|---|
| Sources | `doc/features/groups/requirements.md` (46 requirements: GRP, PAX, ACC, ROOM, ACT, TXP, CAL, QTE, FIN, VAL, UX) and `doc/features/groups/implementation.md` |
| Pages under test | `groups-list`, `groups-summary`, `groups-passengers`, `groups-accommodation`, `groups-rooming`, `groups-activities`, `groups-transport` and `quote`. `groups-calendar` is postponed in TQPro and gets no cases until it is finished. `groupman` and `groupman2` are legacy pages (`implementation.md`, section 11.1) and get no cases. |
| Test data | A `tqa-` tenant on the lab with master data: partner agencies, hotels and activities. A shared procedure sets it up. |
| Draft | The catalogue files, the conventions book (`groups/TB-01`), TB-10 to TB-16 and TB-18 of wave 1 are drafted: wave 1 is complete as a draft in `library/`, with open points in `docs/books/wave-1-draft-notes.md`. |
| Exit of the pilot | The checker passes and the test lead has reviewed the books. One person runs the books on the lab (on paper or from the markdown) and one agent sweep runs the same cases. The lessons go into the conventions book before wave 2 starts. |
| Depends on | **[LAB]**: a `tqa-` tenant provisioned on the lab multi-tenant setup, with DNS and a certificate for its host. **[OWNER]**: review of the tag sheet and of the pilot's results. |

🏁 **M2a: pilot books ready** (inbound groups). This unblocks:
- portal slice 2 with real books;
- the first agent sweep on the lab, with results written as files (AUT-008);
- the automated API suite for inbound groups.

### 3.3 Wave 2: outbound groups

| Item | Value |
|---|---|
| Sources | `doc/features/groups/outbound-use-cases.md` (41 use cases) and `doc/features/groups/outbound-plan.md` |
| Pages under test | `outbound-groups-list`, `-summary`, `-itinerary`, `-passengers`, `-accommodation`, `-rooming`, `-activities`, `-transport`, `-flights`, `-pricing`, `-expenses`, `-sales` and `-invoicing` |
| Note | Outbound shares code with inbound (`groups-core.js`, `TrippaxEntity`), and `outbound-plan.md` asks that every inbound page be tested again after outbound changes. Test objects are tagged so that a run for an outbound change also pulls in the inbound cases of the shared parts. |
| Depends on | M2a and the conventions settled by the pilot. Visa and invoicing steps touch the CRM (the `crm` capability). |

🏁 **M2b: groups books complete.** This is enough for go-live. The first real AWS testing run can cover groups only.

### 3.4 Wave 3: the other features

| Order | Features | How |
|---|---|---|
| 3a | Booking, trip maker and cruise | Converted from the six old documents: `booking/test-cases.md`, `tripmaker/test-cases.md`, `cruise/test-cases.md`, `cruise/uat-test-cases.md` and the two `uat-testbook.xlsx`. Each old document gets its deprecation notice (T5) when its books are merged. |
| 3b | Hotel, flight search, activities, visa, offline tickets, ticketing, trip offers, marketing, and platform and tenants | Written from the feature documents, like groups. The owner sets the order by what is being changed next. |

🏁 **M2c: library complete.** All old test-case documents are deprecated.

## 4. TQPro changes (in parallel)

| No. | What | Needed by | Depends on |
|---|---|---|---|
| T1 | Deployments write `build-info.json` for the API and for `tqweb-adm` | Slice 4 | **[TQPro]** and the lab's manual deploy steps |
| T2 | The endpoint `system/build`, gated by `expose-build-info` | Slice 4 | **[TQPro]** |
| T3 | Cache-busting file names for the `tqweb-adm` assets | The first recorded builds of the admin portal | **[TQPro]** |
| T4 | Reserve `qapro` and `qa-auth` as tenant codes | Step D | Done on 2026-12-26 (TQPro `897c6217`, pushed). The lab still needs the new API build on `api02` and the scripts on `lab-cid`. |
| T5 | A deprecation notice on each old test-case document | Wave 3a, document by document | — |
| T6 | `*.test.perunapps.com` wildcard record, `platform.domain=test.perunapps.com` and `tqa-` tenants on AWS testing | Go-live | **[INFRA]**: DNS. **[EXT]**: the AWS test plant must run the multi-tenant build (TLINQ-115). |
| T7 | The `qa/` adapter endpoints | Phase 2, if needed | **[TQPro]** |

## 5. Phase 1: the portal, built and tested on the lab

| Slice | What | Depends on |
|---|---|---|
| 1 | Base: OIDC sign-in, sessions, CSRF, roles, members, audit, health | M1 (step D) |
| 2 | The import and the library pages | M2a: the inbound-groups books in the lab's Garage. Earlier work can use the specification's example library. |
| 3 | Test runs: sources (including "failed cases of an earlier run", across environments), assignment, version moves on import (VER-001), the order of work, the exit criteria | — |
| 4 | Running a case: Prepare, steps, evidence, retests, build stamps (BLD) and version moves on resume (VER-002 to VER-007) | **[TQPro]**: T1 and T2 live on the lab |
| 5 | *Deferred*: the target adapter | — |
| 6 | Test data of a run, with values typed by hand | — |
| 7 | Tickets: the two deployed states and the retest loop across environments (CYC-002, CYC-003) | **[YT]**: `TQAT` and its service account (step C) |
| 8 | Exports: PDF and xlsx | — |
| 9 | Results per test object and environment | — |
| 10R | The results API and the robot member `lab-runner`. The runners move from files to the API. | **[LAB]**: a runner VM on `pmx01` (VMID 901 and above). The agent-sweep pilot against a person's run of the inbound-groups books. |

The first manual run on the lab portal uses the inbound-groups books.

🏁 **M3: lab portal usable for manual runs** (slices 1–4 and 6).

🏁 **M4: lab portal complete** (slices 7–10R). This is the gate to production.

## 6. Slice 11: production on AWS

| What | Depends on |
|---|---|
| An EC2 box in the test-plant VPC in `ap-south-1`: private subnet, security groups and instance role | **[INFRA]** |
| Proof in the route tables and security groups that no path leads to TQPro production | **[INFRA]** |
| Server blocks for `qapro.perunapps.com` and `qa-auth.perunapps.com` on `gw01.dev`, their DNS records and their certbot certificates | **[INFRA]** |
| The databases `qapro` and `qapro_keycloak` on `pgdb01.dev`: roles, `pg_hba`, security group | **[INFRA]** |
| S3 buckets: evidence (no delete, versioning, archive rule) and builds. The Secrets Manager secret. | **[INFRA]** |
| The Keycloak container on the box, with the realm `qapro` imported from the realm file | — |
| Tailscale on the box, with an ACL limited to the lab hosts it needs | **[INFRA]** and **[LAB]** |
| TeamCity: the build of `main`, deployment by SSH from the `cid01` agent, and the books copy build of `library/` | **[INFRA]** |
| The deploy scripts and runbook in `scripts/qapro/`, until `perun-infra` exists. A rehearsal on a disposable `pmx01` VM. | **[LAB]** for the rehearsal. `perun-infra` does not block. |
| The interim nightly `pg_dump`, and a restore drill | **[INFRA]** |
| The production service account of `TQA` | **[YT]** |

🏁 **M5: QAPro production deployed.** Build 1 answers on `qapro.perunapps.com`, sign-in works, and the S3 policy checks pass.

## 7. Go-live and after

🏁 **M6: the first real AWS testing run**, covering inbound and outbound groups. It depends on:
- M5 and M2b;
- **[INFRA]** and **[EXT]**: T6, meaning the wildcard DNS record, the multi-tenant build on AWS testing and `tqa-` tenants with groups master data;
- **[INFRA]**: the automated backup of `pgdb01.dev` (the interim dump is acceptable for the first run);
- **[YT]**: `TQA`, proved by its test ticket.

🏁 **M7: lab runners report to production.** They post to `qapro.perunapps.com` over HTTPS (CYC-013).

Phase 2:

| What | Depends on |
|---|---|
| Wave 3 of the books continues, at the owner's pace | M2b |
| Test sets, starting with the smoke set after each AWS deployment. Groups is the first. | — |
| The reports of phase 2: defects, environments, time and coverage | — |
| Agent-sweep cases turned into Playwright scripts, starting with groups | Several sweeps of results |
| The test-account search (T7, slices 5 and 6) | **[TQPro]**. Only if typing values by hand proves too slow. |

## 8. Critical path

The critical path runs:
1. M1: the lab VM, the realm and YouTrack.
2. M2a and T1/T2, which are needed before slices 2 and 4.
3. M4: the lab portal complete.
4. Slice 11: AWS production.
5. M6: the first real run.

The books no longer sit on the critical path after M2a. Only groups (M2b) is needed for go-live.

Two dependencies outside this project are worth starting early:
1. **The multi-tenant build on AWS testing (TLINQ-115).** The first AWS run needs `tqa-` tenants there.
2. **The backup of `pgdb01.dev`.** It protects TeamCity and the test databases today, not only the portal.

The infrastructure of slice 11 can be done at any time before slice 11: buckets, the secret, DNS, and the databases and roles on `pgdb01.dev`. Doing it while the lab slices are built takes slice 11 off the critical path.

## 9. Slice records (DEL-010)

### Slice 1: the base

Branch `slice-1`, from `dev` after `a16d1ac`.

**Built**
1. Settings from `QAPRO_` variables:
   - an unknown variable stops the start (ARC-031); empty is told apart from missing (ARC-032);
   - every problem is named at once (ARC-033), without values (ARC-034);
   - secrets are redacted in every text (ARC-035); settings that go together are checked together (ARC-036).
2. Start-up checks the database revision against the code (ARC-022) and the provider's discovery. `/healthz` and `/readyz` answer without a session.
3. OIDC sign-in with PKCE S256, against the realm client of `qapro-realm.json`:
   - a signed sign-in cookie of ten minutes, deleted at the callback;
   - every check of the ID and access tokens;
   - the one-time code is required (amr `otp`).
4. Sessions:
   - a 256-bit identifier; the database keeps only its SHA-256;
   - 8 hours absolute and 20 minutes idle, with the expiry inside the query;
   - the role is re-checked every 10 minutes with the refresh token, and the newest refresh token is kept;
   - a lost role or a refused re-check ends the session;
   - sign-out works without a live session, so a session that went idle still ends at the provider (IAM-008).
5. CSRF: the header `X-QAPRO-CSRF` plus an Origin equal to the public origin, on every change. The Origin is checked before the session is read, so a refused change neither keeps the session alive nor runs its re-check.
6. Roles and rights:
   - the four roles and the table of 12-identity-and-access section 5; the highest realm role wins;
   - every route declares its right;
   - a refusal shows "This page needs …" and is audited.
7. Members:
   - made at the first sign-in; the role follows the token at sign-in and at the re-check, audited, and only then: between re-checks a session acts on its own token's role and writes nothing (IAM-051);
   - two first sign-ins at once make one member (an advisory lock per subject).
8. End access (IAM-052 as changed for TQPro): a test lead or an administrator ends the access of a tester, never their own, and every session of the tester ends at once.
9. The audit: a sentence for each code; the page Members and audit, with the latest changes for an administrator; the page Audit, with filters by member, area and day.
10. Pages: the sign-in page, My work (empty), How it works, Members and audit, Audit, Not allowed and the error page. Navigation shows each role only the pages it opens (decision 27).
11. The first migration (`0001`):
    - members, sessions and the audit, with the CHECK constraints;
    - the grants of `qapro_app`: no DELETE anywhere, and no UPDATE on the audit;
    - the CLI `python -m qapro.db.migrate`, under an advisory lock.
12. Lab scripts in TQPro `scripts/qapro/lab/portal/`: `portal-setup.sh`, run once by the owner, and `portal-deploy.sh`.

**Checks**
- `make check`: ruff, ruff format, mypy strict and 132 unit tests.
- `make check-db`: 49 integration tests against PostgreSQL 16 in a throwaway container (`tools/test-db.sh`).
- `make browser-check` (QA-030 to QA-032): 172 checks passed, with `docs/slices/slice-1/browser_check.py`.
  - The portal runs on the test database with the fake provider and a fake clock. The provider's sign-in and sign-out pages run on a local HTTPS server, which headless Chromium reaches by the provider's name.
  - Each role at 1,360 and 390 pixels: the sign-in by keyboard, the top bar, every page, Tab reaching every control, no sideways scroll, the refusal sentences, End access behind the dialog by keyboard, the audit filter, sign-out, and sign-out after 21 idle minutes.
  - Run against the code before the review fixes, the same script fails 11 checks, among them the sign-out after idle minutes that signed the member in again.
- Mutations (QA-020): 73 of 73 caught, with `docs/slices/slice-1/mutations.py`.
  - The first run caught 48 of 53. Four survivors got a test: the issuer of the discovery document, the gate's own check of an ended member, the sessions revoked by End access, and strict template variables. The fifth survivor was a wrong text in the script itself.
  - Three rules from the author's review, then 17 from the independent review, were added afterwards. Two survivors came up on the way. The absolute end in the session query was still enforced by the new liveness check of `touch`, so a direct test of each query now holds each place on its own. The claim of the re-check survived one run because the test's three requests did not always meet; they now all read the session before any of them claims.
  - The script gives each test run a bytecode cache of its own (`PYTHONPYCACHEPREFIX`). Python trusts a cached module whose source has the same size and the same second of change, so a mutation restored within that second could run stale code; it once left the suite failing after a run. Later slices copy the script with this fix.
- The development box needs, once: `pip install -r requirements-dev.txt`, `.venv/bin/playwright install chromium`, and on a box without a desktop the libraries Chromium loads (on this box: the packages of `libatk1.0-0t64`, `libatk-bridge2.0-0t64`, `libxcomposite1`, `libxdamage1`, `libxfixes3`, `libxrandr2`, `libgbm1`, `libasound2t64`, `libatspi2.0-0t64`, `fontconfig` and `fonts-liberation`).

**Deviations from the spec, for the owner**
1. Route-level tests and the model-against-migration test run in the integration suite, against a real database. The spec puts parts of them in the unit suite (QA-010).
2. A refused page is audited as `page_refused`, as mockup screen 23 shows.
3. `/` without a session shows a sign-in page instead of redirecting to the provider, so the redirect after sign-out cannot loop.

**Review before the commit**
Fixed, each with a test:
- Logging was not configured, so uvicorn dropped every INFO line of the portal. `web/logs.py` now writes the member and the route on each line (ARC-080).
- `/audit?member=²` or a number beyond a bigint gave a 500; the filter now takes up to 18 ASCII digits.
- A `groups` claim that is not a list was read character by character; it is now ignored, with a warning.
- A 401 inside a page script lost the query string of the page.

Left as they are, by choice:
- The re-check is claimed before the provider call. A crash that is neither `SignInFailed` nor `ProviderUnavailable` would leave the session unchecked for ten more minutes. The OIDC client wraps every error of the provider in those two; the independent review found one answer that was not wrapped, now fixed.
- Every request with a session writes `last_seen_at`. That is cheap at the lab's scale; batch it if the portal grows.
- A second sign-in in the same browser leaves the earlier session to idle out.

**Independent review (QA-040)**
An agent given the code and the spec, not this record, reviewed pull request 1. It found no P0, one P1, four P2 and five P3. Each was checked against the code; all ten are fixed, each with a test that fails on the old code.
- P1. Sign-out after the session went idle signed the member back in: the POST got 401, the page script followed it to the sign-in, and the provider's own session signed the member in silently (IAM-008). Sign-out now needs no live session: it checks the Origin, checks the CSRF token of any session row the cookie names, ends that row, and returns the provider's sign-out with the ID token hint. A 401 no longer deletes the cookie, which sign-out needs; the page script never turns a sign-out or a keep-alive ping into a sign-in.
- P2. Two sessions with tokens of different ages flipped the member's role on every request, each flip audited. Only a sign-in or a re-check now writes the role (IAM-051).
- P2. After a refusal for the one-time code, the next sign-in could come from the provider's cookie and lack the code again. The button now asks the provider for a fresh sign-in (`prompt=login`). The lab acceptance should still try it on purpose (IAM-005).
- P2. The audit's hour was the database session's local time under the heading "Time, UTC". The table uses a UTC filter, and every connection sets its time zone to UTC.
- P2. The browser check was not built; the reason given (the real provider is needed) did not hold under QA-032. It is built now.
- P3. A change from another origin kept the session alive before CSRF refused it. The Origin is now checked first.
- P3. A request meeting End access between the gate's read and write still passed. Marking the session used now refuses a session revoked or past its end meanwhile.
- P3. A token answer of status 200 that is not JSON escaped as a 500. It is now a failed sign-in or re-check.
- P3. The downgrade of `0001` dropped members and the audit with their rows (OPS-016). It now refuses while either holds rows.
- P3. Tests that claimed more than they proved: GETs that change nothing is now shown on the database for every GET route; requests that meet at the re-check refresh once; and the refusal labels of EXECUTE and LEAD now name the administrator, held to the rights table by a test.

**Building blocks for later slices**
1. **A route and its right.**
   - A route declares `Depends(require(Right.X))`. That one line signs the member in, checks CSRF on every POST, and audits a refusal.
   - `test_routes.py` fails for a route without a right.
   - A new right needs three entries in `auth/rights.py`: the `Right` member, a row in `_GRANTS` and a sentence in `RIGHT_LABELS`.
2. **A refusal with a sentence.**
   - The domain raises its own exception with a sentence (like `EndAccessRefused`), and the route turns it into `web.errors.Refused(sentence, status)`.
   - `app.js` shows the sentence as a toast; a page navigation gets the HTML error page.
   - From slice 2, one base class `domain.errors.RuleRefused(sentence)` would save a new exception for each rule.
3. **The audit.**
   - `db.audit.insert(conn, action=…)` goes inside the same transaction as the change.
   - Each new code needs three entries: the code in `db/audit_codes.py`, its area in `AREAS`, and a sentence in `domain/audit.SENTENCES`. `test_audit_sentences.py` fails when one is missing.
4. **Transactions and concurrency.**
   - One `async with engine.begin()` per change, committed before the response (ARC-040). A refusal's audit row gets a transaction of its own (ARC-041).
   - Three patterns, ready to copy:
     - a row lock: `members.by_id(conn, id, lock=True)`, used by End access;
     - an advisory lock per key: `members.lock_subject`, for two first sign-ins;
     - a conditional `UPDATE … WHERE <seen value> RETURNING` claim: `sessions.claim_recheck`.
   - The claim pattern is the shape for "take a free case" and "close a run" in slice 3.
   - A provider or YouTrack call never runs inside a transaction (ARC-042): read, commit, call, then write. `auth/gate.py` shows the order.
5. **Pages.**
   - `ctx(request).renderer.page(request, "x.html", principal, active="key", **values)` renders inside the top bar; `bare(...)` renders without a member.
   - Templates extend `base.html`. `StrictUndefined` makes a misspelt variable an error, and the filters `date`, `time` (UTC) and `role_label` follow UX-014.
   - A new top-bar entry is one `NavItem` in `web/nav.py`, with its right, so each role sees only what it opens (IAM-045).
6. **Buttons that change something, with no new script.**
   - `data-qa-post="/url"`, with an optional `data-qa-confirm="Question?"` and `data-qa-confirm-ok="Label"`.
   - `app.js` asks in the dialog, posts with the CSRF header, shows the answer's `detail` as a toast and reloads the page.
   - For a form, `post(url, body)` in `app.js` is the one place that sends JSON.
7. **Time.** Every rule takes `now` from `ctx(request).clock`. The tests use `FakeClock.advance(minutes=…)`, so a time rule is tested without sleeping.
8. **Settings.**
   - A new setting is one entry in `config/settings.py`; an unknown `QAPRO_` variable stops the start.
   - Settings that go together, such as the YouTrack URL, token and project, are already checked together.
   - A secret stays a `Secret` until the line that uses it calls `.reveal()`.
9. **Tables and migrations.**
   - A new table sets `info={"grants": WRITTEN_ONCE | CHANGED_IN_PLACE}` in `db/tables.py`.
   - Its migration `000N` is hand-written, with constraint names from the naming convention and its grants. `qapro_app` never gets DELETE.
   - Four tests then hold the table to the rules:
     - the columns, CHECKs, indexes, unique keys and foreign keys of the model match the database;
     - each value set equals its CHECK;
     - no grant gives DELETE;
     - the app role cannot change a written-once table.
10. **Outside calls.** Only modules in `HTTP_MODULES` of `test_layers.py` may import an HTTP library. The YouTrack client of slice 7 gets its own `new_http_client()` beside it, and its module name goes into that list.
11. **Tests.**
    - The `portal` fixture runs the app on the test database with the fake provider and a fake clock.
    - The helpers: `sign_in(portal, new_user([...]))`, `csrf(page)` for a POST, `rows(portal, sql)`, and `actions(portal)` for the audit trail.
    - `tools/test-db.sh` and `make check-db` give a fresh PostgreSQL 16. Each slice copies `docs/slices/slice-1/mutations.py` to its own folder for QA-020.
    - `portal.browser()` gives a second browser with cookies of its own, for journeys of two members or two sessions.
    - The fake provider can slow its refresh (`refresh_delay`), count refreshes, answer with a body that is not JSON, and record the `prompt` of a sign-in.
    - Each slice copies `docs/slices/slice-1/browser_check.py` and runs it with `make browser-check SLICE=slice-N`. Its `Run` helpers sign in by keyboard, check the top bar, Tab through every control, check sideways scroll and refusals, and sign out.
12. **Lab deploy.** `scripts/qapro/lab/portal/portal-deploy.sh` (TQPro) deploys any committed tree of the repository, including its migrations.

**Not built in slice 1**
- Nothing of the slice. The real provider's behaviour is checked at the lab acceptance.

**Open items**
- The lab acceptance: the owner signs in once per role through `auth.vanevski.net`, and tries on purpose a sign-in without the one-time code, then the button Sign in after it, and sign-out after 25 idle minutes.
