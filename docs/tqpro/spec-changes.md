# Changes to the specification for TQPro

This file lists every point where the TQPro portal departs from the generic specification in this folder. It also names the changes that TQPro itself needs. The values (addresses, keys, names) are in [target-profile](target-profile.md).

Status: draft of 2026-12-06. Every rule here comes from a decision the owner made on 2026-12-06, unless it is marked **Assumption**.

A requirement of the specification that this file does not name applies unchanged.

| Mark | Meaning |
|---|---|
| **Dropped** | Not built. The text stays in the specification so it can come back. |
| **Replaced** | Not built as written. The new rule given here takes its place. |
| **Changed** | Built, with the difference given here. |
| **Deferred** | Built later, at the time given here. |
| **New** | A requirement the specification does not have. New requirements use the prefixes BLD (builds), VER (versions), AUT (automation) and CYC (the cycle). |

## 1. Summary

| Area | Decision | Section |
|---|---|---|
| Members | No internal/external split, now or later. | 2 |
| Feature flags | TQPro has none. | 3 |
| Target adapter | None in phase 1. Values are typed by hand. Later, POST endpoints in tqapi. | 4 |
| Builds | The portal records the build of every step save, read from the environment. Runs no longer hold builds. | 5 |
| Releases | None yet, only build numbers. | 6 |
| Environments and the cycle | Lab (automated runners), then AWS testing (manual testers). Production is never an environment. | 7 |
| Case versions | An import moves untested work to the newest version. A test in progress moves when it starts or continues. | 8 |
| Automation | Agent sweeps and scripted suites post results to the portal as a robot member, on the lab only. | 9 |
| Hosting | AWS, in the network of the TQPro test plant. The lab portal is the only test installation. | 10 |
| Identity | Its own realm `qapro`: on `auth.vanevski.net` for the lab portal, and on its own Keycloak at `qa-auth.perunapps.com`. | 11 |
| Library | Books in the `library/` folder of the portal's repository `qapro` replace the old test-case documents. | 12 |

## 2. No external members

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| IAM-012 | Changed | The groups mapper stays, because the roles are given through groups. No group marks a member as internal. |
| IAM-013 | Dropped | There is no internal group and no setting `QA_INTERNAL_GROUP`. |
| IAM-041 | Dropped | No cap on roles. |
| IAM-050, IAM-051 | Changed | There is no internal mark to record or compare. |
| IAM-052 | Changed | A test lead or an administrator may end the access of any tester, not only an external one. |
| IAM-054, IAM-055 | Changed | Members and audit lists the members without a mark. |
| IAM-057 | Dropped | No single sign-on is planned. |
| FMT-111, FMT-112 | Changed | The profile marks no capability as privileged. Capabilities only tell the tester what a case needs. |
| RUN-043, RUN-050, RUN-051, RUN-063 | Dropped | Any tester may take any case. |
| RUN-052 | Changed | Without the sentence on external testers. |
| EXE-004 | Changed | The portal still reads the needs of the version again before a start or resume, to show them. They never take the case away. |
| ENV-012 | Dropped | |
| TKT-013 | Changed | The description still names the tester, because testers have no YouTrack accounts of their own. |
| OPS-071 | Changed | The lab realm has one user for each role and no external tester. |
| DM `member.works_for` | Dropped | The column and its constraint are not created. |
| Slice 3 | Changed | Without "the internal-only rule". |

## 3. No feature flags

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| FMT-050, FMT-052, FMT-092 | Changed | An item of Uses names a test account or a shared procedure. A flag is not a valid item. |
| FMT-051, FMT-055 | Dropped | |
| FMT-082 | Changed | Without the placeholder `{flag}`. |
| TD-060 to TD-074 (section 6 of chapter 9) | Dropped | There is no page Environment data and no flag sweep. |
| EXE-010 | Changed | Prepare shows no flags. |
| EXE-015, EXE-016 | Dropped | |
| EXE-017, EXE-018 | Changed | The fingerprint and the written-once record cover the test data only. |
| ENV-051, ENV-052 | Dropped | |
| ENV-072 | Changed | Only the search timeout of 5 seconds remains, for when the adapter comes. |
| ARC-050 | Changed | The background tasks are the ticket sweep and the build read (BLD-001). |
| DM `case_use.flag_off`, `test_data_item.flag_scope`, chapter 5 section 9 (`flag_setting`, `flag_change`, `flag_read`, `flag_tenant_state`, `execution_flag`) | Dropped | |
| Slice 10 | Dropped | Its place in phase 1 goes to the build read (section 13). |

## 4. The target adapter

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| ENV-005 | Changed | Both environments start without an adapter. Testers type the values of test accounts from the catalogue's per-environment columns. |
| ENV-010 to ENV-039, ENV-050, ENV-053, ENV-060, ENV-061, ENV-070, ENV-071, ENV-073, ENV-074 | Deferred | Built after phase 1, when typing values by hand proves too slow. |
| ENV-011, ENV-030 | Changed, for when it is built | The adapter follows TQPro's convention: Jersey endpoints under `qa/` in tqapi, every call a POST with its parameters in the body, listed in `config/api-roles.properties`. The contract of `examples/target-adapter.openapi.yaml` is rewritten from GET to POST. Its token is a static token of its own for each environment, checked as ENV-031 to ENV-034 say, and it opens the `qa/` endpoints and nothing else. It is not TQPro's internal API key, which opens every endpoint. |
| ENV-020 | Changed, for when it is built | The registry is a table `qa_test_tenant` in the platform database. Its rows name only tenants whose code starts with `tqa-`, and the adapter's tests check both the table and the prefix. **Assumption** |
| Slice 5 | Deferred | |
| TD-022 to TD-025 (search and pick) | Deferred | They need the adapter. Without it, the tester types the value, as ENV-005 allows. The rest of chapter 9 is built in slice 6, with values typed by hand. |

## 5. Builds

The owner's rule: a change of build does not matter to the test process, but the portal must know which build each step passed or failed on.

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| RUN-012 | Replaced | By BLD-001 to BLD-008. A run holds no builds. |
| Part 1 of a run, the field Builds | Dropped | |
| DM `test_run_build` | Replaced | By the tables of BLD-008. |
| GEN-017 | Changed | A result names the builds of each of its steps, as BLD-003 records them. |
| EXE-005 | Changed | The header shows the live builds of the run's environment (BLD-005) in place of the builds of the run. |
| REP-011 | Changed | A cell shows the builds of the latest test as a range when its steps ran on more than one build, such as "API 643 to 645". |
| TKT-012 | Changed | The description names the builds of the failed step. A ticket fills the YouTrack field *Found in build* with the API build, if the project has that field. |
| Lesson 17 | Kept | Every result names a build it actually ran on. |

New requirements:

**BLD-001** A background task reads the build of each component of each environment every 60 seconds, with a timeout of 5 seconds per read. It reads the API from `system/build` and the admin portal from `/build-info.json` (target profile, section 11.1). A failed read keeps the last known build and marks it unconfirmed. It never ends the loop.

**BLD-002** Each set of builds the task sees is stored once. It is written as an observation of the environment: the builds of every component, the commit of each, and the times it was first and last seen.

**BLD-003** Every save of a step result, and every entry of its history (`step_change`), records the observation current at that moment. So do the start of a test, the pass of Prepare and the close.

**BLD-004** A save within 60 seconds after a new observation is marked "build uncertain", because the tester may have checked the step before the deployment. The step history shows the mark.

**BLD-005** The header of a test shows the live builds of its environment. When they change while the test is open, a banner says so with the old and the new build.

**BLD-006** The case page shows each step with its latest status and the build of that status. A history panel lists every change of the step with its build, so a step that failed on 642 and 643 and passed on 645 shows all three.

**BLD-007** When the two API nodes behind the gateway answer different builds, the observation records the component as "mixed", with both builds.

**BLD-008** Data model: a table `environment_build` (id, environment, first_seen_at, last_seen_at, a digest of the set that is unique with the environment) and a table `environment_build_component` (`environment_build_id`, component, build, commit, `mixed_with`). There are columns `environment_build_id` on `step_result`, `step_change` and `execution` (at start, at Prepare and at close), and `build_uncertain` on `step_result` and `step_change`. Observations are written once. Only `last_seen_at` is updated.

## 6. Releases

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| Part 1 of a run, the field Release | Changed | Hidden while the profile has no release pattern. |
| REP-004 | Changed | Bounded by one run in place of "the runs of one release". |
| REP-020 to REP-024 | Changed | The page Readiness opens on the newest test run of `aws_test`, with a dropdown for the others. It shows that run's exit criteria, its open tickets and its Critical and High cases that have not passed. For each case it also shows the latest lab result whose API build is the same as, or newer than, the AWS build. |
| REP-025 | Kept | The page informs the owner. It never says a build is ready. |

When TQPro starts naming releases, the field and the original pages come back unchanged.

## 7. Environments and the cycle

The TQPro cycle:

1. Code is developed on the lab, deployed by hand, and checked by the automated runners.
2. A satisfactory lab result leads to a push and a deployment to AWS testing, where manual testing happens.
3. Each defect is fixed and retested on the lab first, then deployed to AWS testing again.
4. When the manual cases pass, the code goes to production.

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| ENV-001, ENV-003 | Changed | Two environments, `lab` and `aws_test`. Production is never listed. |
| TKT-001 | Changed | The states of the QA project hold two deployed states, *Deployed in lab* and *Deployed in AWS testing*, in place of one. |
| TKT-060 | Changed | By CYC-002. |
| TKT-062, TKT-063 | Changed | Only a retest on the environment where the ticket was found sets Verified or Reopened. A retest on another environment adds a comment (CYC-003). |
| Source "An earlier test run" (chapter 6, section 3) | Changed | Built in phase 1, in slice 3, and allowed across environments (CYC-001). |
| RUN-081 | Changed | By AUT-006 for runs of the robot member. |
| Test sets (RUN-110 to RUN-113) | Kept as designed | The smoke test after each AWS deployment is the first set to make in phase 2. |

New requirements:

**CYC-001** A lab run may take as its source the failed and blocked cases of an AWS testing run. The source names that run: "Failed and blocked cases of run 41 (AWS testing)".

**CYC-002** A ticket that reaches *Deployed in lab* offers a retest in a lab run that holds its case: to the robot when the case is automated, otherwise to the developer named by the test lead. A ticket that reaches *Deployed in AWS testing* offers the manual retest in the AWS run where it was found, as TKT-061 says.

**CYC-003** A retest on an environment other than the one where the ticket was found adds a comment to the ticket with its result, its build and a link, and changes no state. A failed lab retest therefore shows on the ticket before anyone deploys to AWS.

**CYC-004** The gate from the lab to AWS testing is the exit-criteria indicator of the lab run. The gate to production is the indicator of the AWS run together with the page Readiness. The owner decides at both gates. The portal deploys nothing.

## 8. Case versions

The owner's rule: an import moves the cases and steps that have not been executed to the newest version. When a test starts or continues, the portal offers the steps and data of the newest version.

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| IMP-044 | Replaced | By VER-001. An import changes the lines of Draft and Running runs. It never changes a closed test or a closed run. |
| RUN-003 | Changed | Start sends the cases to the testers. It no longer fixes versions: a line follows the newest version until its case is tested. |
| RUN-060 | Replaced | A line points to the newest version of its case. Each test records the versions it ran on (VER-006). Every query that shows a test joins the versions of that test, never the line. |
| RUN-061, EXE-095 | Dropped | There is no button Take the newer versions. VER-001 does the same automatically. |
| RUN-062 | Kept | A withdrawn case keeps its version and its line. |
| RUN-064 | Replaced | The page of the run says how many tests in progress will move to a newer version when they continue. |
| RUN-065 | Kept | A newer version takes the defaults of new accounts. A value a tester kept stays. |
| EXE-002 | Changed | The first start takes the newest version. |
| EXE-003 | Changed | A resume first applies VER-002. |
| EXE-092 | Changed | A retest starts on the newest version. |
| GEN-017 | Kept | A closed test on an older version is marked stale in reports. |
| DM `step_result` | Changed | It references the step of a version (`step_id`) and not only a number. The unique key `(execution_id, step_number)` becomes one active row per step, and a replaced row gets `superseded_at`. |
| Slice 3, slice 4 | Changed | Slice 3 builds VER-001 in place of the button. Slice 4 builds VER-002 to VER-007. |

New requirements:

**VER-001** In its own transaction, an import moves every line of a Draft or Running run whose case has no test to the newest version of the case. The page of the import first says how many lines will move and how many tests in progress will update when they continue, and the test lead confirms.

**VER-002** When a tester starts or continues a test in progress whose case has a newer version, the portal moves the test to the newest version before it shows a page. Closed tests never move.

**VER-003** Steps are matched by content, the action and the expected result, not by number. A step that keeps its content keeps its status, what the tester saw, its note, its files, its time and its build. A changed step goes back to Not run, with the earlier result shown beside it as in a retest (EXE-093). A new step is Not run. A removed step's result stays in the history with its files, and leaves the list of steps.

**VER-004** Prepare is done again only when the preconditions, the table Test data, Uses or the test objects changed. Values of test data that still apply stay.

**VER-005** The tester sees one notice that names the change, such as: "This case changed since you started (v3 → v4): step 5 changed, step 7 is new. Your results for steps 1 to 4 and 6 are kept."

**VER-006** A test records each version it ran on, with the time of each move, in a table `execution_version` that is written once. Reports and exports say "started on v3, finished on v4".

**VER-007** A save from a page that shows an older version is applied to that version first. Then VER-003 runs and the page reloads. No input is lost and no save is refused for this reason.

**VER-008** The robot member (section 9) posts results against the version digest it ran. A result for a version that is no longer the newest is kept as a result of that version.

## 9. Automation

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| IAM-001 | Changed | A second way in exists for runners only: AUT-001. Members still sign in only through OIDC. |
| TKT-010 | Changed | A failed step of the robot offers no ticket. It waits on the lab run's list of failures for a developer (AUT-005). |
| EXE-035 | Changed | A sixth reason for Blocked, "Needs a person", used only by the robot. |
| RUN-081 | Changed | By AUT-006. |

New requirements:

**AUT-001** A results API under `/api/runner/` accepts results from the automated runners. Each runner has its own token of at least 32 random bytes. The portal stores only its SHA-256 and compares it in constant time. A token opens the results API and nothing else. Every call is audited.

**AUT-002** The results API acts as the robot member `lab-runner`, with the role tester. It may create and close tests only in runs of the environment `lab`. A call for another environment is refused and audited.

**AUT-003** A runner reports, for each case, the version digest it ran (VER-008) and, for each step, the status, what it saw, its files and the build it read itself. The portal stamps its own observation (BLD-003). When the two builds differ, the step is marked "build uncertain".

**AUT-004** Files from a runner pass the evidence rules of chapter 8 unchanged: sniffed type, the refused types, size limits and no delete.

**AUT-005** The robot never creates or joins a ticket. Its failed and "Needs a person" steps appear on the run page in a list of their own, where a developer either opens a ticket from them, which makes the developer the ticket's tester, or retests by hand.

**AUT-006** In a run whose tests the robot executes, criterion 3 (no open ticket) is off by default. The test lead may turn it on. Robot runs count toward the lab gate only and never toward the AWS gate (CYC-004).

**AUT-007** The agent sweep is a runner like the scripted suites. The runner signs the browser in itself, so the model never sees a password. It asks the model for a fixed JSON result for each step, and makes exact checks itself. A pilot compares one sweep with a person's run of the same cases before sweep results count toward the lab gate.

**AUT-008** Until the results API exists, runners write their results as files in the `qapro` repository, one file for each sweep.

**AUT-009** A runner signs in only to hosts whose name starts with `tqa-` (CYC-015). Its configuration refuses any other host before a browser opens.

## 10. Hosting and operations

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| OPS-001 | Changed | One production installation serves both environments. It runs in the VPC of the AWS test plant, not a network of internal tools. It has no path to TQPro production. |
| OPS-002 | Changed | The gateway is the test plant's `gw01.dev.perunapps.com`. |
| OPS-003 | Changed | The server identity may also read the database backup prefix and write to it (OPS-015). The rest is unchanged. |
| OPS-004 | Changed | 4 GB of memory, for the Keycloak container. **Assumption** |
| OPS-010 | Changed | The database host is the test plant's `pgdb01.dev.perunapps.com`, beside TeamCity's database, which is what the specification intends. It holds two databases, `qapro` and `qapro_keycloak`, each with its own owner and application roles. `pg_hba.conf` and the security group admit the portal box only. Any later restore of the TQPro test databases on that host is done one database at a time, never for the whole host. |
| OPS-015 | Changed | `pgdb01.dev` has no automated backup yet, and one will be set up for the whole host. Until it exists, a nightly `pg_dump` on that host writes `qapro` and `qapro_keycloak` to the build bucket under `qapro-backup/`, kept for 30 days. A restore drill runs before the first real run, against whichever backup is in place by then. |
| OPS-020 | Kept | Built from `main`. The lab portal is deployed from `dev`. |
| OPS-021 | Changed | The test-plant TeamCity agent deploys over SSH with a deploy key and takes the host lock first, as TQPro is deployed. TQPro's production agent is never used. The statement that denies remote commands (OPS-003) still applies to the box's own identity. |
| OPS-027 | Changed | The deploy scripts, the realm file and the runbook live in `perun-infra`, the project-wide infrastructure repository, in `qapro/`. Until it exists they live in `scripts/qapro/` of the TQPro repository and move with the rest of `scripts/`. |
| OPS-030 | Changed | A TeamCity build of the `qapro` repository copies `library/` to `qa-books/` on each merge to `main`. For the lab portal, the copy script writes to the lab's Garage (bucket `perun-qapro-builds`) by hand, with the key `qapro-books`. |
| OPS-040, EVD-022, EVD-024 | Kept | Garage in the lab cannot prove the no-delete policy, versioning or the archive rule: it has no bucket policies and no versioning, and a key that may write may also delete. They are checked on S3 in the runbook right after the first production deployment (OPS-082). |
| OPS-070 | Changed | The lab box is a VM on `pmx03`, built by the owner. It runs Garage, a single-node S3-compatible store in Docker, in place of MinIO, whose free edition is archived (decision 25). It has no mail catcher: the lab realm sends real mail through Zoho, with an app-specific password kept only in the Keycloak console (decision 24). Its database `qapro` is on the lab's PostgreSQL 16 host `dev-db03`, as production's is on `pgdb01.dev`. The identity provider is the lab Keycloak `auth.vanevski.net` (section 11), not a container. Rehearsals (OPS-028) and the integration tests' throwaway databases (OPS-073) run on disposable VMs on `pmx01`, VMID 901 and above. |

New requirements:

**CYC-010** The lab portal is the portal's only test installation. A build reaches production only after it has passed on the lab. Production holds the real QA record. No data moves between the two installations in either direction.

**CYC-011** The lab portal sends tickets only to the YouTrack test project, never to the QA project. Its settings name the test project's key, and its start-up refuses the QA project's key.

**CYC-012** The lab portal mirrors production: the same Ubuntu release, PostgreSQL 16, as on `pgdb01.dev`, the same Keycloak major version and the same realm file.

**CYC-013** Once the production portal is live, the lab runners post their results to the production portal over HTTPS. The lab portal holds only results from testing the portal itself.

**CYC-014** The tailnet ACL lets the production portal reach only the lab hosts it needs (target profile, section 11.2).

**CYC-015** Every tenant made for QA has a code, a host and a realm that start with `tqa-`. No other tenant of a test environment takes part in a test run.

## 11. Identity

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| IAM-010, IAM-014 | Changed | The realm `qapro` belongs to the portal alone, on both Keycloaks, so no group is shared with another application. |
| IAM-017 | Changed | The realm is kept as a file in the infrastructure repository: client, PKCE, redirect addresses as parameters, mappers, flow, no users. One script imports it into the lab Keycloak and into the production Keycloak. |
| IAM-003 | Changed | The portal accepts only tokens whose issuer is its own realm and whose audience is `qapro`. TQPro's `JWTValidator` already refuses a token from a realm that no tenant owns, so the portal's tokens open nothing in TQPro. |
| Delivery step D | Changed | The identity provider script runs against `auth.vanevski.net`, not a container on the lab box. |

## 12. Library

| Requirement | Mark | Rule for TQPro |
|---|---|---|
| Phase 0, slice 0.1 | Changed | Phase 0 runs in three waves ([plan](plan.md), section 3): inbound groups as the pilot, then outbound groups, then the other features. Groups books are written new from the feature documents, with each case citing its requirement (`REQ-…`) or use case as source evidence. The six old documents of the profile's section 12 are converted in wave 3. API-only cases go to the API suite instead. Each old document gets a deprecation notice that points to the `qapro` repository when its books are merged. |
| FMT-105 | Kept off | No two-column tables. |
| FMT-123 | Changed | A TeamCity build of the `qapro` repository runs the checker on every pull request that changes `library/`. |

## 13. Delivery plan

| Step or slice | Change |
|---|---|
| A | Done: the target profile has no open items. Section 14 of the profile lists what must be set up. The order of work is in [plan](plan.md). |
| C | Two YouTrack projects, the QA project and the test project, each with its own service account and a test ticket. |
| D | As section 11. The owner builds the lab VM. |
| 1 | Without the internal mark. |
| 2 | Unchanged. |
| 3 | VER-001 in place of the button. The source "An earlier test run" with CYC-001. |
| 4 | The build read (BLD-001 to BLD-008) and the version moves (VER-002 to VER-007). |
| 5 | Deferred (section 4). |
| 6 | Without search and pick. |
| 7 | Two deployed states, and CYC-002 and CYC-003. This makes the retest loop part of phase 1. |
| 8, 9 | Unchanged, apart from the builds per step in exports and cells. |
| 10 | Replaced by slice 10R: the results API and the robot member (AUT-001 to AUT-006, AUT-008). |
| 11 | With the hosting of section 10: `ap-south-1`, the database on `pgdb01.dev`, Keycloak in a container on the box, deployment by SSH from TeamCity. |
| Phase 2 | Test sets, starting with the smoke test after each AWS deployment. The adapter, if typing values by hand proves too slow. |

## 14. Changes in TQPro

| No. | Change | Where | When |
|---|---|---|---|
| T1 | Write `build-info.json` (`component`, `build`, `commit`, `built_at`) into each `api-NNN` and each `tqweb-adm` release folder at deployment. This covers the manual lab deployments and the TeamCity deployments. | Deploy scripts, lab runbook | Before slice 4 |
| T2 | Add the endpoint `POST system/build`, guest, which returns `build-info.json`. It answers only when `expose-build-info=true` is set in `tlinqapi.properties`. Add it to `config/api-roles.properties`. | tqapi | Before slice 4 |
| T3 | Build file names of the `tqweb-adm` assets that change with each build (cache-busting), if they do not already. | tqweb-adm build | Before the first sweep that records admin portal builds |
| T4 | Add `qapro` to `TenantCodes.RESERVED` and to `TQ_RESERVED_CODES` in `scripts/lib/tqpro-common.sh`, because it is the portal's realm on the lab Keycloak. Add `qa-auth` too, in case AWS testing tenants ever sit directly under `perunapps.com`, where it is the portal's Keycloak host. The existing test keeps the two lists in sync. | tqcommon, scripts | Before the realm is created |
| T5 | Mark the old test-case documents as deprecated, pointing to the `qapro` repository. | `doc/features/*` | When Phase 0 ends |
| T6 | Tenants made for QA use the prefix `tqa-` (CYC-015). On AWS testing, `platform.domain` is `test.perunapps.com` and a wildcard record `*.test.perunapps.com` points to the test plant's gateway, so `tenant-provision.sh` finds DNS for every new test tenant. This is configuration and a rule for the people who make tenants; no code changes. | AWS testing configuration, DNS of `perunapps.com`, test-tenant runbook | Before the first AWS run |
| T7 | The `qa/` adapter endpoints and the table `qa_test_tenant` (section 4). | tqapi, platform migration | Deferred |
