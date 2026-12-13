# 10. Tickets in YouTrack

A failed step becomes a YouTrack ticket in a project of its own, the QA project, filled in from the execution. The portal keeps which steps each ticket covers, reads the ticket states back and, in phase 2, retests a fix and writes the outcome back.

## 1. The QA project **[Built]**

The defects that a test finds before production are triaged and fixed in the QA project. The project of production defects stays for production. A defect found by a test reaches production with its fix, so the QA project needs no state for the production deployment.

**TKT-001** The owner opens the QA project in YouTrack before phase 1 ends. Its fields and states follow the tables below. Values in angle brackets come from the profile.

| Field | Kind | Values |
|---|---|---|
| Type | Enum, project-own set | Bug, Cosmetics, Usability Problem, Performance Problem, Exception, Wrong test case. |
| Priority | Enum | Show-stopper, Critical, Major, Normal, Minor. Or the priorities the profile names. |
| Subsystem | Owned field | `<subsystems>`, the same values as the project of production defects. |
| Assignee | User | The triage person is a value. |
| Fix versions, Fixed in build | As in the project of production defects | |
| Environment | Enum, project-own set | One value for each environment of the profile, such as Lab, DEV and UAT. Never production. |
| Test Case | Text | The case keys that the ticket covers, such as `TC-37-04, TC-37-05`. |
| Test Run | Text | The names of the test runs that the ticket covers. |
| State | State, project-own set | See the next table. |

| State | Meaning |
|---|---|
| Submitted | The portal created the ticket. Nobody has triaged it yet. |
| Open | Triaged, waiting for work. |
| In Progress | A developer works on it. |
| Deployed in `<environment>` | The fix is on that environment. One state for each environment of the profile that receives deployments, such as Deployed in dev and Deployed in uat. |
| Reopened | A retest failed. |
| Verified | A retest passed in the portal. Open, until the triage closes it. |
| Duplicate, Can't Reproduce, Won't fix, Obsolete, Done, Incomplete | Resolved. |

**TKT-002** The type Wrong test case marks a fault of the book rather than the target. The triage sets it.

**TKT-003** A new ticket goes to the triage person named in the settings. Without one, it has no assignee.

**TKT-004** The portal sends every ticket, comment, file and state as one service account of YouTrack, with a reduced role on the QA project and read access to the project of change tickets. The portal holds a token of its own on that account, with the scope YouTrack only, so it can be revoked alone.

**TKT-005** Before the first real ticket, a test ticket made with the service account MUST prove that it writes every field the portal sets and reads it back. The owner closes it and keeps it.

## 2. Creating a ticket **[Built]**

**TKT-010** Only a failed step offers a ticket. A blocked step goes to the test lead.

**TKT-011** The portal proposes the ticket from the execution. The tester reads every field, completes the summary and may change the rest before sending.

| Field | Proposed value |
|---|---|
| Summary | `TC-37-04 step 4: `, which the tester completes as a plain statement of the fault. 3 to 160 characters. |
| Type | Bug. |
| Priority | From the priority of the case: Critical → Critical, High → Major, Normal → Normal, Low → Minor. The profile MAY change the mapping. The triage sets the final value. |
| Subsystem | The default subsystem of the first test object of the case. |
| Environment | The value of the environment of the run. |
| Test Case | The case key. |
| Test Run | The name of the run. |
| Assignee | The triage person. |
| Description | Six parts, as below. At most 20,000 characters. |

**TKT-012** The description has six parts, in this order:

```markdown
**What happens**

<what the tester saw at the failed step>

**What should happen**

<the expected result, with the placeholders filled in>

**Where**

<environment>, API build 86, app build 31, test run "26.12 retest", Chrome 131 on Linux. ACC-OWNER is Rao Test Studio (tenant 2353). ACC-MEMBER is Asha Rao (user 811).

**How to reproduce**

The preconditions of TC-37-04:

- <each precondition, filled in>

The steps 1 to 4, with the values filled in:

1. <action 1>
2. <action 2>
3. <action 3>
4. <action 4>

**Evidence**

`shot-1.png` and `console.txt`, attached. The test in the portal: https://qa.example.com/tests/812

Tester: <full name>.

**Likely subsystem**

App Platform, from TO-07 Content planner.
```

**TKT-013** The description names the tester, because an external tester has no YouTrack account.

**TKT-014** The description MUST hold no password, token or customer data. The files confirmation covers the files. The text comes from the tester, who is told so on the panel.

**TKT-015** When the run names a change ticket, the portal links the new ticket to it as related.

**TKT-016** The portal attaches the files of the step and adds the link back to the test.

**TKT-017** The portal stores the key from the answer of YouTrack and never makes one up. A key that does not match the pattern of the project is an error: "YouTrack answered something the portal cannot read. Look for the ticket in the QA project."

**TKT-018** The portal writes the ticket row and its covered step in the transaction of the request, after YouTrack answered. A ticket that YouTrack made just before a failure of the database stays in YouTrack without its row. This limit is accepted and logged.

**TKT-019** A file that YouTrack refuses leaves the ticket in place. The page says which files are missing. YouTrack down keeps nothing, and the panel says to try again or decide later.

**TKT-020** Without the URL and the token of YouTrack, the panel says that the portal cannot send tickets, and the fault waits.

## 3. Joining an open ticket **[Built]**

**TKT-030** The panel of a failed step lists the open tickets of the same run, and the open tickets of the same case and step from other runs.

**TKT-031** Joining adds a comment to the ticket with the new files and a link to the test. One fault then has one ticket.

```markdown
Seen again in the portal in TC-37-04, step 4: Development, API build 87, test run "26.12 retest 2", Firefox 133.

**What happens**

<what the tester saw>

`shot-2.png`, attached. The test in the portal: https://qa.example.com/tests/845

Tester: <full name>.
```

**TKT-032** A join sets the fields Test Case and Test Run to every case and run that the ticket now covers, joined by commas, so a search of either field finds it.

**TKT-033** A join MUST lock the ticket row until its commit, so two joins at once both land and the fields hold both cases.

**TKT-034** A step makes one ticket at most. A step that a ticket already covers offers no second ticket.

**TKT-035** A ticket counts in every run whose steps it covers: on the page of each such run, in its exit criteria and in its panels.

## 4. Reading the states back **[Built]**

**TKT-040** A background task reads the tickets every five minutes, and once at start-up. It writes nothing to YouTrack.

**TKT-041** Each sweep reads the open tickets and those resolved in the last 30 days. The first sweep after a start, and one sweep a day after it, read every ticket, because a ticket resolved earlier can be reopened.

**TKT-042** One GET reads at most 50 tickets, the open ones first. The database is read before the calls, and each answer is written in a short transaction after its call, so no database connection waits on YouTrack. A sweep has at most 2 minutes. A sweep given up keeps what it wrote.

**TKT-043** Each GET takes the time of its read just before it is sent. The write locks the ticket rows in the order of their ids and compares under the lock. It skips a ticket that a later read already wrote. Two processes reading at once, as during a deployment, write one change, and an older answer never replaces a newer one.

**TKT-044** A failed sweep, YouTrack down, a refused token, an answer that cannot be read or a database that does not answer MUST NOT end the loop. It logs and carries on. A batch that fails leaves its tickets as they were.

**TKT-045** YouTrack refuses a whole query with HTTP 400 when one of its keys is unknown. The portal then splits the batch in halves until each unknown key stands alone. A ticket moved to another project comes back under another key, so a key that the answer leaves out is asked alone.

**TKT-046** A key that YouTrack refuses alone, or answers alone under another key, is gone. The ticket keeps its values, gets the time of the first read that found it gone, and counts as closed, shown as "Not in `<QA project>`". Only the daily read of every ticket asks for it again. A read that finds it clears the mark.

**TKT-047** The read keeps the state, the priority, the type, the subsystem and the time of the resolution. Each change that a read sees is written once into the history of the ticket. A priority that YouTrack leaves empty keeps the one the portal holds.

**TKT-048** The time of resolution is YouTrack's own `resolved`. When YouTrack gives none for a resolved state, it is the time of the read that first saw a resolved state. It is cleared when the ticket leaves the resolved states.

**TKT-049** The time of verification is the time of the read that first saw Verified. It stays while the ticket stays Verified or moves to a resolved state. It is cleared when the ticket moves to any other state, and a later Verified gets a new time.

**TKT-050** Before the first read, a ticket holds the values the portal sent. Each page that shows a ticket says when it was read.

**TKT-051** A ticket is open while its state is not resolved and it is not gone.

## 5. The retest loop **[Designed]**

**TKT-060** A ticket that reaches the deployed state of the environment where it was found brings a retest. A defect found on an environment without its own deployed state, such as a lab, is retested at the deployed state the profile maps to it, such as Deployed in dev.

**TKT-061** The retest is a new execution of the whole case in the same run. It goes to the tester of the failed execution, and the test lead may change that. My work lists it as a retest that waits. A closed run reopens for it, after the test lead agrees.

**TKT-062** A passed retest sets the state Verified, with a comment that names the retest and links to it.

**TKT-063** A failed retest sets the state Reopened, with a comment holding what the tester saw and the new files.

**TKT-064** The portal sets a state with one command call and checks the answer. A refusal leaves the retest result in the portal and says that the state was not set.

**TKT-065** When the triage resolves a ticket as Wrong test case, the portal marks the case for the test lead on the report Defects. The book is corrected in the library repository, and the next import makes a new case version.

## 6. A fix and its pull request

**TKT-070** A pull request that fixes a ticket of the QA project names the change ticket of the feature. The commit message names the QA key. One pull request may hold several commits. This keeps the history of the feature in one place. It is a rule of the target team, recorded here because the portal's links rely on it.

## 7. The YouTrack calls **[Built]**

The portal calls the REST API of YouTrack with `Authorization: Bearer <token>` and `Accept: application/json`, through an HTTP client with a timeout of 20 seconds.

| Purpose | Call |
|---|---|
| Create | `POST /api/issues?fields=idReadable,customFields(name,value(name))` with `{"project": {"id": "<project id>"}, "summary": ..., "description": ..., "customFields": [...]}` |
| An enum field | `{"name": "Type", "$type": "SingleEnumIssueCustomField", "value": {"name": "Bug"}}` |
| An owned field | `{"name": "Subsystem", "$type": "SingleOwnedIssueCustomField", "value": {"name": "App Platform"}}` |
| A user field | `{"name": "Assignee", "$type": "SingleUserIssueCustomField", "value": {"login": "<login>"}}` |
| A text field | `{"name": "Test Case", "$type": "TextIssueCustomField", "value": {"text": "TC-37-04"}}` |
| Attach | `POST /api/issues/{key}/attachments?fields=id,name`, multipart with one part `files` for each file. |
| Comment | `POST /api/issues/{key}/comments?fields=id` with `{"text": ...}` |
| Relate | `POST /api/commands` with `{"query": "relates to FEAT-7", "issues": [{"idReadable": "<key>"}]}` |
| Set the text fields | `POST /api/issues/{key}?fields=idReadable` with the two text fields. |
| Set a state **[Designed]** | `POST /api/commands` with `{"query": "State Verified", "issues": [...], "comment": ...}` |
| Read | `GET /api/issues?query=issue id: QA-1, QA-2&fields=idReadable,resolved,customFields(name,value(name))&$top=<n>` |
| A link for people | `<YouTrack URL>/issue/<key>` |

**TKT-080** Every key that goes into a path or a query MUST match the key pattern of the project first.

**TKT-081** A failure becomes an error with a sentence for the member, which never holds the address or the token. HTTP 401 and 403 say "YouTrack refused the token of the portal. Tell the administrator." HTTP 400 says "YouTrack refused the ticket:" and the first 200 characters of YouTrack's message. A network failure says "YouTrack does not answer. Try again in a moment, or decide later."

**TKT-082** Some YouTrack instances sit behind a web application firewall that refuses requests from some HTTP libraries. The reference found that one firewall refused a POST from Python's urllib. The client MUST be a full HTTP client, and the first deployment MUST prove a create through the real network path.

**TKT-083** The YouTrack client is the only module that calls YouTrack. A port of the tracker, such as an interface `Tracker`, lets tests use a fake and lets another tracker be added later. The rules of tickets live in the domain layer and call the port.

## 8. Settings **[Built]**

| Setting | Meaning |
|---|---|
| `<PREFIX>_YOUTRACK_URL` | The address of YouTrack. Without it, no ticket is offered. |
| `<PREFIX>_YOUTRACK_TOKEN` | The token of the service account. A secret. Required with the URL. |
| `<PREFIX>_YOUTRACK_PROJECT` | The internal identifier of the QA project, such as `0-5`. |
| `<PREFIX>_YOUTRACK_ASSIGNEE` | The login of the triage person. Empty leaves new tickets without an assignee. |
