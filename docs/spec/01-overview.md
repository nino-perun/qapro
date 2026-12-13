# 01. Overview

## 1. The problem

Manual tests of a web application are often written as documents and recorded in spreadsheets. The spreadsheets fall behind the documents. Evidence lands in folders that someone names. Defects are typed into a tracker by hand, with half the context missing. Nobody can say which tests ran on which build, or whether a release is ready.

The portal solves this. The tests stay written as markdown in git, where they are reviewed like code. The portal imports them, leads each tester case by case and step by step, keeps every result with its evidence, and raises defects in YouTrack with the full context filled in.

## 2. What the portal does

**GEN-001** The portal MUST keep a library of test cases, imported from markdown books in a git repository. The books stay the master. The portal never edits them.

**GEN-002** The portal MUST let a test lead build a test run from any mix of books, test objects and single cases, for one environment and one build.

**GEN-003** The portal MUST lead a tester through one case at a time, in four parts: Prepare, Steps, Clean up and Close.

**GEN-004** The portal MUST record the status of every step, what the tester saw, a note, the evidence files, who executed it and the time spent.

**GEN-005** The portal MUST create a YouTrack ticket from a failed step, filled in from the execution, or add the fault to an open ticket.

**GEN-006** The portal MUST show the progress of a test run, the results of each test object on each environment, and the exit criteria of a run as an indicator.

**GEN-007** The portal MUST export a test run as a PDF and an xlsx file. The export is the record of the run.

**GEN-008** The portal MUST NOT write into the git repository of the books, and MUST NOT read the source code of the target application.

## 3. The actors

| Actor | What they do |
|---|---|
| Administrator | Manages members and the integration settings. Reads the audit. Can do everything a test lead does. |
| Test lead | Imports the books, builds and closes test runs, assigns cases, frees held cases, reads every run and exports. |
| Tester | Executes the cases assigned to them or taken by them. Receives steps sent by others. Creates tickets. Reads only their own runs and the library. |
| Viewer | Reads every run and report and exports. Records no result. A developer who follows a ticket link into the portal is a viewer. |
| Internal member | A member who works for the company that owns the target application. Only internal members may take a case that needs a privileged capability, such as a database session. |
| External member | A contractor or another outside person. Always a tester at most. Signs in like everyone else. |
| Product owner | Decides that a release is ready. The portal informs the decision and never takes it. |
| Triage person | Receives each new ticket in YouTrack and decides what happens to it. |
| Identity provider administrator | Creates the accounts of members in the identity provider. The portal holds no credential that manages users. |
| Target application | Exposes a small read-only endpoint to the portal, the target adapter. Through it the portal searches test accounts and reads feature flags. |
| YouTrack | Holds the QA project where tickets of failed steps live. |
| The build of the books | Copies the library folder of one commit to object storage, where the portal imports it. |

## 4. The main flows

### 4.1 From a book in git to a library in the portal

1. A test author writes or changes a book in markdown, in the library repository. A checker script applies the import rules before the merge.
2. After the merge, a build copies the library folder of that commit to object storage, with a small manifest.
3. A test lead opens the page Import, chooses the copy and presses Import. Later, the build calls the same import API itself.
4. The portal checks each book. It refuses a broken book with every fault named and keeps its earlier version. It imports the rest.
5. A case gets a new version only when its content changed. A running test run keeps the versions it started with.

### 4.2 From a change to a test run

1. A developer names the test objects that a change touches, in the feature ticket.
2. The test lead creates a test run: a name, the environment, the builds, the release or ticket it serves, and the exit criteria.
3. The test lead adds sources: the test objects of the change, a whole book, or single cases, narrowed by priority.
4. The test lead reviews the test data the run needs, and names a member to prepare each account that is not ready.
5. The test lead assigns the cases to testers, or presses Share, and starts the run.

### 4.3 From an assigned case to a result

1. The tester opens My work. A card names the one next thing to do.
2. Prepare shows what the case needs, its test data with the values for this environment and this tester, and its preconditions. The tester confirms the browser and ticks each precondition.
3. The tester executes each step, marks it Passed, Failed, Blocked or Not applicable, and adds what they saw and the evidence.
4. A tester who cannot do a step, such as one that needs a database, sends it to another member. That member executes it and sends it back.
5. After a failed step the tester creates a ticket, joins an open ticket, or decides later.
6. Clean up lists the postconditions. The tester confirms each one, or writes a note to the test lead.
7. The portal derives the result of the case from its steps, and My work names the next case.

### 4.4 From a ticket to a retest

1. The portal reads the state of its tickets from YouTrack every five minutes.
2. When a ticket reaches the deployed state of the environment where it was found, the portal offers a retest to the tester of the failed execution. **[Designed]**
3. A passed retest sets Verified on the ticket. A failed retest sets Reopened, with the new evidence. **[Designed]**

### 4.5 From test runs to a release decision

1. Each test run shows four exit criteria as an indicator.
2. The page Release readiness gathers the runs of one release, their open tickets by priority, and the Critical and High cases that have not passed.
3. The product owner decides. The export of each run is its record.

## 5. Scope

### 5.1 In scope

1. The library, the import and the checker rules.
2. Test runs, executions, evidence, test data and exports.
3. YouTrack tickets: create, join, read back, and the retest loop.
4. Sign-in through an OIDC identity provider, four roles, the internal or external mark and the audit.
5. The target adapter contract, which the target application implements.
6. The follow-up pages and the reports.

### 5.2 Out of scope

1. Running automated tests. A later phase MAY post the results of browser test specifications as executions.
2. Editing books in the portal. A later phase MAY offer an editor that opens a pull request against the library repository.
3. Managing user accounts in the identity provider.
4. Reading the source code or the database of the target application directly.
5. Tests on production. The books do not run there, unless the target profile says otherwise and the owner accepts the risk in writing.
6. Confidentiality agreements with external testers. They are made outside the portal.

## 6. Principles

**GEN-010** The books are the single master of every test case. The portal stores imported versions and never changes them.

**GEN-011** Nothing is deleted. A withdrawn case, a removed source, a replaced value and a taken-away file keep their rows, with the time of the change. The application database role holds no DELETE grant on any table.

**GEN-012** Every write leaves an audit row in the same transaction. The one exception is the save of a step field, which has its own written-once history.

**GEN-013** The portal never asks for, shows or keeps a password, a token or a one-time code of the target application.

**GEN-014** No password of a target test account passes between people. Each tester creates their own accounts, or staff prepare them.

**GEN-015** The words on the pages are direct statements in plain words. No abbreviations, no reasons and no references to decisions.

**GEN-016** Every page of a tester shows the next thing to do.

**GEN-017** A test result names the case version, the environment and the builds it was tested on. A result of an older version is marked as stale.

**GEN-018** The portal reads the target application only through the target adapter. It holds no database user and no credential of the target other than the adapter token of each environment.

**GEN-019** One installation of the portal serves every environment. The environment is a field of a test run.

## 7. Phases

The delivery plan in [18-delivery-plan](18-delivery-plan.md) sets the order. In short:

| Phase | What it delivers |
|---|---|
| 0 | The books in the new format, with the three catalogue files and a checker script. No portal code. |
| 1 | The portal: sign-in, members, audit, import and library, test runs, execution with evidence, test data, tickets, the run and test object pages, exports. |
| 2 | Reading ticket states back, the retest loop, notifications, test sets, and the reports Release readiness, Coverage and gaps, Defects, Environment and test data, and Effort. |
| 3 | Results of automated specifications posted as executions, an editor that opens pull requests, and sign-in of internal members through the company's single sign-on. |

## 8. What the reference implementation proved

The reference served real testers on its production box from 25 November 2026. By 5 December 2026 it had reached these figures, which set the scale this specification is designed for.

| Measure | Value |
|---|---|
| Books | 49 books, of which 2 hold only conventions. |
| Test cases | About 600, with about 4,700 steps. |
| Test objects | 26. |
| Shared procedures | 17. |
| Test accounts | About 40, in two collections. |
| Database tables | 43, after 15 migrations. |
| Code | About 19,000 lines of Python, 3,100 lines of templates and 900 lines of page script. About 11,800 lines of tests. |
| Checks | About 770 unit tests and 195 tests against a real database. |

A library ten times larger needs no change of design. The import reads the whole library in a few queries, as [04-import](04-import.md) says.
