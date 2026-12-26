# YouTrack setup: the projects `TQA` and `TQAT`

Delivery step C. The rules come from [10-ticketing](../spec/10-ticketing.md), the [target profile](target-profile.md), section 7, and the [spec changes](spec-changes.md), section 7.

| Project | Status |
|---|---|
| `TQAT` | Created by the owner on 2026-12-26, internal id `0-3`. Subsystem values copied from `TQ`. Service account `qapro-test-bot` with its token works (checked 2026-12-26). Proved on 2026-12-26 by the test ticket `TQAT-1` (section 6), which the owner closes and keeps. |
| `TQA` | Open. Needed before slice 11 (production). |

## 1. Project type

Both projects use YouTrack's **Default** template, which is plain issue tracking. Scrum and Kanban add sprints and boards that nothing uses. Help Desk is built for outside reporters, agents and SLAs, while the portal's testers have no YouTrack accounts and every ticket comes in through one service account.

| | `TQA` | `TQAT` |
|---|---|---|
| Name | TQPro QA | The test project of the lab portal |
| Used by | The production portal | The lab portal only. Its start-up refuses the key `TQA` (CYC-011). |
| Leader | The owner | The owner |
| Notifications | Normal | Muted for the team, so lab tickets mail no developer |

The two projects are set up alike, so a ticket proved in `TQAT` proves `TQA`.

## 2. Fields

A field marked **own set** gets a value set of its own for the project. The shared default set is not changed, because other projects use it.

| Field | Kind | Values |
|---|---|---|
| Type | Enum, own set | Bug, Cosmetics, Usability Improvement, Performance Improvement, Exception, Wrong test case. Other types may stay; the portal never proposes them. |
| Priority | Enum | Show-stopper, Critical, Major, Normal, Minor |
| State | State, own set | Section 3 |
| Subsystem | Owned field | The values of `TQ` (TripQlub). Sharing `TQ`'s set keeps them equal; a copy must be kept in step by hand. |
| Assignee | User | The owner, as the triage person, must be a value. |
| Environment | Enum, own set | Lab, AWS Testing. Never production. |
| Test Case | Text | The case keys that the ticket covers |
| Test Run | Text | The names of the runs that the ticket covers |
| Fix versions | Version | As in `TQ` |
| Fixed in build | Build | As in `TQ` |
| Found in build | Build, optional | As in `TQ`. When the field exists, the portal fills it with the API build (TKT-012, as changed). |

The portal sets fields by name, so the names are exactly these.

## 3. States (own set)

| Not resolved | Resolved |
|---|---|
| Submitted, Open, In Progress, Deployed in lab, Deployed in AWS-T, Reopened, Verified | Duplicate, Can't Reproduce, Won't fix, Obsolete, Done, Incomplete |

The template's *Fixed* and *To be discussed* go. Verified is not resolved: a retest passed, and the ticket waits for the triage to close it. A state-transition workflow, if one is attached, must let the portal move a ticket from a *Deployed in …* state to Verified or Reopened by command.

## 4. Service accounts (TKT-004)

| Account | Project | Role there | Elsewhere |
|---|---|---|---|
| `qapro-bot` | `TQA` | A reduced role, such as "QA portal" | QA Reader on `TQ`, and on `TLINQ` while runs name its tickets |
| `qapro-test-bot` | `TQAT` | The same role | The same. Nothing on `TQA`. |

A YouTrack role is defined once and takes its scope from where it is granted: QA Reader granted in the access settings of `TQ` gives read on `TQ` only. The built-in Observer role must not get Read Issue, because every account holds it across YouTrack.

The reduced role reads the project and its issues, creates and updates issues, adds comments and attachments, links issues and applies commands. It deletes nothing and administers nothing.

Each account has a permanent token with the scope YouTrack only, so one can be revoked alone. A token is a secret: the owner creates it and stores it. On the lab it goes into a root-only file on `dev-qa2`.

## 5. What the portal needs back

- The internal id of each project, such as `0-12` (setting `QA_YOUTRACK_PROJECT`).
- The login of the triage person (setting `QA_YOUTRACK_ASSIGNEE`): `nvanevski`, the owner.

## 6. The test ticket (TKT-005)

Before the first real ticket, a ticket made with the service account writes every field that the portal sets and reads each back. A script does it, reading the token from its file and never printing it. The owner closes the ticket and keeps it. `TQAT` is proved in step C; `TQA` when production is set up.

## 7. Check of `TQAT` on 2026-12-26

Read with `qapro-test-bot` through a private draft, which was deleted.

| Item | Found | Wanted |
|---|---|---|
| Priority | As wanted | |
| Type | Bug, Cosmetics, Exception, Feature, Task, Usability Improvement, Performance Improvement, Epic, Security Update, Remove Feature, Wrong test case | A copy, not shared. The owner keeps YouTrack's names (Usability Improvement, Performance Improvement); the docs follow them. |
| State | Submitted, Open, In Progress, To be discussed, Reopened, Deployed in lab, Deployed in AWS-T, Verified; resolved: Can't Reproduce, Duplicate, Done, Won't fix, Incomplete, Obsolete | The owner keeps *Deployed in AWS-T*; the docs follow it. *To be discussed* is extra and harmless. |
| Assignee | `perunyt` and the group TQPro QA Test Team; `nvanevski` is assignable | `nvanevski`, the owner, as the triage person |
| Subsystem | 20 values, every value of the books among them | |
| Fix versions, Affected versions, Fixed in build | Present, with no values yet | |
| Environment, Test Case, Test Run | Added later the same day. Environment holds Lab and *AWS Testing* (a typo fixed the same day) | As wanted |
| Found in build | Missing | Optional |
| Access of `qapro-test-bot` | After the fixes of the same day: the role QA Reader (Read Issue, Read Comment) on `TQ` and `TLINQ`, and Contributor on `TQAT`, which includes Update Issue, Link Issue and the private fields, and also the delete permissions. The built-in Observer role is granted to every account across YouTrack, so it is left with its two original permissions. | Read on `TQ`, and on `TLINQ` while runs name its tickets. On `TQA`, a role without delete (TKT-004). |

## 8. The test ticket `TQAT-1` (2026-12-26)

Made by `scripts/qapro/youtrack/yt-test-ticket.py` in TQPro as `qapro-test-bot`, with Python's standard HTTP client from the owner's workstation. YouTrack's firewall did not refuse it (TKT-082); the proof through the network path of the portal box comes with its first deployment.

| Step | Result |
|---|---|
| Create with Type, Priority, Subsystem, Environment, Assignee, Test Case, Test Run and the six-part description | Passed. The key matched the pattern of `TQAT`. |
| Attach a file, add a comment (TKT-016, TKT-031) | Passed |
| Rewrite Test Case and Test Run, as a join does (TKT-032) | Passed |
| Set *Deployed in lab*, then *Verified*, by command with a comment (TKT-064) | Passed. A value with spaces goes without braces: `State Deployed in lab`. |
| Read every value back | Passed. Verified is not resolved. |
| Assignee | The run used `perunyt`, a wrong choice of the agent. The ticket was moved to `nvanevski` by command the same day and read back. |
| Link as *relates to* a change ticket (TKT-015) | Not run: it also shows on the change ticket, so it waits for a ticket the owner names (`RELATE_TO`). |
