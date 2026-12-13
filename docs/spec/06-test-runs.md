# 06. Test runs

A test run selects test cases from any books for one purpose, one environment and one set of builds. A test lead builds it, assigns it and starts it. Testers execute its cases. The test lead closes it.

## 1. The life of a test run **[Built]**

```
           create                 start                 close
  (none) ─────────▶ Draft ───────────────▶ Running ───────────────▶ Closed
                     │  ▲                    │  ▲                      │
                     │  └── change ──────────┘  └──── reopen ──────────┘
                     └── sources, test data, testers can change in Draft and Running
```

**RUN-001** A test lead or an administrator builds and changes a test run. Every change leaves one audit row in the same transaction.

**RUN-002** A new test run has four parts, each a page: describe the run, choose the cases, the test data, and assign the testers.

**RUN-003** Start moves a run from Draft to Running. It fixes the case version of every line and sends each assigned case to its tester's My work at once.

**RUN-004** Close moves a run from Running to Closed. A closed run is read-only: its tests, its test data pages and its preparers refuse every change.

**RUN-005** Reopen moves a closed run back to Running. The audit names who reopened it.

**RUN-006** A test run stays open until its tickets are resolved, unless the test lead closes it earlier and accepts the open tickets. The page of the run says how many tickets are open when the test lead presses Close.

**RUN-007** Nothing of a run is deleted. A removed source or line keeps its row with the time of the removal.

## 2. Part 1: describe the run **[Built]**

| Field | Required | Rule |
|---|---|---|
| Name | Yes | 1 to 200 characters, spaces collapsed. |
| Environment | Yes | A dropdown of the environments of the profile. Never tabs, because more environments may come. |
| Builds | No | One field for each build component of the profile, such as API build and app build. |
| Release | No | Matches the release pattern of the profile, such as `26.12`. |
| Change ticket | No | Matches the change ticket pattern of the profile, such as `FEAT-7`. |
| Planned start | No | A date. |
| Evidence on every step | No | A switch. When on, a passed step needs a file too. For a release acceptance. |
| Exit criteria | Yes | Four switches, all on by default. Section 9 defines them. |

**RUN-010** A running run MUST keep its environment. A value kept for one environment means nothing on another.

**RUN-011** A draft run MUST keep its environment once a tester kept a value of test data in it.

**RUN-012** A run MUST keep its builds once a test of it started. Each result and each ticket names the builds of its run. The page of the run shows them as fixed.

**RUN-013** The buttons Test this book and Test this test object, in the library, create a new draft run with that book or test object as its first source. The run, its first source and their audit rows MUST be written in one savepoint, so a refused book never leaves an empty draft behind.

## 3. Part 2: choose the cases **[Built]**

A test lead adds sources. Each source says why its cases are in the run.

| Source | What it adds | Reason, written by the portal |
|---|---|---|
| A book | Every case of the book. | "Book TB-37." |
| A test object | Every case of the test object. The main route for a change. | "Test object TO-07, named in FEAT-7." |
| Single cases | Cases found by key, words, priority, verified item or ticket. | The test lead's words. |
| An earlier test run **[Designed]** | Its failed and blocked cases, for a retest after a fix. | "Failed and blocked cases of run 41." |
| A test set **[Designed]** | Every case of a saved list, or of a rule read again now. | "Test set Smoke after deployment." |

**RUN-020** Each source MAY narrow its cases by priority, such as the Critical and High cases of three test objects.

**RUN-021** A case that two sources hold is in the run once. The line names the first source that chose it.

**RUN-022** Each source MUST record the cases it chose when it was added, written once. When a source is removed, a case stays if another source chose it, whatever a later import changed in the library. The line then names that other source.

**RUN-023** A withdrawn case is never added. Single cases that the library lacks are not dropped in silence. The source keeps the known keys, and the answer, the audit row and the page name the others.

**RUN-024** The smallest unit is a whole test case. A run never holds some steps of a case.

**RUN-025** For a change, the test lead takes the test objects that the developer named in the change ticket. The portal reads nothing from the code repository.

**RUN-026** The page shows, for each source, how many cases it added and how many were already in the run.

## 4. Part 3: the test data **[Built]**

**RUN-030** The page Test data of a run lists every test account that the cases of the run use, with its state for each tester: Ready, Not set, Choose again, or New for each run. [09-test-data](09-test-data.md) defines the states.

**RUN-031** A case that uses a user also needs that user's tenant. The page counts the tenant, and the test lead may name who prepares it.

**RUN-032** The test lead names the member who prepares each account that is not ready, with a note. A viewer cannot be named. The named member reads the page even without a case in the run.

## 5. Part 4: assign the testers **[Built]**

**RUN-040** The test lead gives cases to testers in four ways: the whole run to one tester, a whole book to one tester, chosen cases to one tester, or one case to one tester.

**RUN-041** The test lead MAY take the tester away from a case that has not started.

**RUN-042** Share divides the cases without a tester between the testers the test lead ticks, by this algorithm:

1. The load of each ticked tester starts at the steps of the cases they already hold in the run.
2. The free cases are grouped by book. The groups are taken in order of their total steps, the largest first, then by book key.
3. Each group goes to the ticked tester with the lowest load. A tie goes to the tester ticked first.
4. A case of the group that needs a privileged capability goes to the internal tester with the lowest load, when the taker is external. With no internal tester ticked, it stays free.
5. Each given case adds its steps to the load of its tester.

**RUN-043** A case that needs a privileged capability MUST go only to an internal member. The assign page lists only the testers who may take it. A refused assignment names the case.

**RUN-044** The panel Testers shows the cases and the steps of each tester.

**RUN-045** A started case stays with its tester until the test lead frees it.

## 6. Who may take which case **[Built]**

**RUN-050** A case needs a privileged capability when a shared procedure in its Uses lists one, as [03-test-library-format](03-test-library-format.md), section 7 says.

**RUN-051** Before a test starts, the portal MUST read again what the case version needs. When it now needs a privileged capability and the tester is external, the case loses its tester, and the answer and the audit name it.

**RUN-052** A tester may take a free case of a running run with one button, if they may take it. An external tester sees the free cases of every running run.

**RUN-053** Two testers who press Take at once MUST NOT both get the case. The take locks the run row, so a close, a share and every other change of the run wait for it. The second press gets a sentence that the case was taken.

**RUN-054** A tester reads only the test runs that hold a case of theirs. Test leads, administrators and viewers read every run.

## 7. Case versions in a running run **[Built]**

**RUN-060** A run keeps the case versions it started with. Every query that shows a line MUST join the version of the line, never the last version of the case.

**RUN-061** The button Take the newer versions moves the lines that have no test yet to the last version of their case. A line with a test keeps its version.

**RUN-062** A withdrawn case keeps its version and its line.

**RUN-063** When the newer version needs a privileged capability and the tester is external, the tester loses the case. The answer and the audit name it.

**RUN-064** The page of the run says how many lines have a newer version.

**RUN-065** A case that comes into a started run, by a new source or a newer version, takes the defaults of the books of new accounts. A value a tester kept already stays.

## 8. The order of work **[Built]**

**RUN-070** The order of work is: Critical cases first, then High, Normal and Low, then by book position, then by case position.

**RUN-071** The line Depends on of a case names the cases that run before it. A case that the run holds moves to just before the first case that depends on it, and takes its place. A chain moves as a whole. **[New]** A cycle is broken at the case met first, and the page warns.

**RUN-072** The line Leads into of a case names the cases after it. Each of them depends on it, as if it had written Depends on.

**RUN-073** A choice such as "TC-03-02 or TC-03-03" needs one of them.

**RUN-074** A case waits while a case it depends on has not passed in its run. Its line in My work and its Prepare say so. The wait warns and blocks nothing, because what a case needs may already hold.

**RUN-075** A case that the run does not hold makes no wait. The pages name it.

**RUN-076** My work names as the next case the first case in the order of work that waits for no other case. When each case waits, it names the first.

**RUN-077** The test lead MAY choose another order for a run. **[Designed]**

The reference first ordered by priority alone, and 10 of 29 stated pairs ran the wrong way round. An order that ignores dependencies wastes testers' time on cases whose preconditions are not met yet.

## 9. Exit criteria **[Built]**

**RUN-080** Each test run shows its exit criteria as an indicator, such as "3 of 4 met". The indicator informs the release decision and does not take it.

**RUN-081** The four default criteria are:

| No. | Criterion | Met when |
|---|---|---|
| 1 | Every Critical case passed. | Each Critical line has a latest test that passed. |
| 2 | Every High case ran. | Each High line has a latest test that closed, with any result. |
| 3 | No open ticket of the two highest priorities. | No open ticket that covers a step of the run has the priority Show-stopper or Critical, as last read from YouTrack. |
| 4 | No step is blocked because an environment is down. | No step result and no Prepare of the run is blocked with the reason "The environment is down". |

**RUN-082** The test lead may turn each criterion off for a run. A criterion that is off does not count. A run with all four off shows "None chosen".

**RUN-083** Each criterion shows a short detail, such as "12 of 14 passed." or "QA-41, QA-44 open."

**RUN-084** A ticket counts in every run whose steps it covers, not only in the run that made it.

**RUN-085** The priorities of criterion 3 come from the profile, as the two highest ticket priorities.

## 10. The page of a test run **[Built]**

| Part | What it shows |
|---|---|
| The next step card | The first thing that needs the test lead, such as a blocked case or a sent step that waits. |
| Header | The name, the state, the environment, the builds, the release, the ticket and the dates. The buttons the reader may use: Start, Close, Reopen, Take the newer versions, Assign testers, Export PDF and Export xlsx. |
| Progress | The cases by result: Passed, Failed, Blocked, Being tested and Not started. The same counts for each test object, each book and each tester. |
| Exit criteria | The indicator, each criterion with its detail. |
| Blocked | The blocked steps and cases by reason. |
| Sent steps | The steps that wait with another member, with their age. |
| Tickets | The tickets that cover a step of the run, with priority, state and the time of the last read. |
| Testers | One row for each member who holds a case or spent time on a step of the run: cases, steps and time. The reader's own row comes first. A button shows the rows after the sixth. |
| Clean-up notes | The notes of tests that could not clean up. |
| Cases | Each line in the order of work: key, title, priority, tester, result, the number of tests and the version. |

**RUN-090** Time is shown under the rules of [14-reporting-and-exports](14-reporting-and-exports.md), section 5. Test leads and administrators see every tester's time. A tester sees their own. A viewer sees none.

**RUN-091** Two members with the same name get one row each. Rows key on the member, never the name.

## 11. The list of test runs **[Built]**

**RUN-100** The page Test runs lists the runs the reader may read: name, environment, release, state, the progress and the exit criteria indicator. Running runs come first, then drafts, then runs closed in the last 30 days. An older closed run is found by a filter.

**RUN-101** The indicator in the list MUST count the same tests as the page of the run. The reference once counted the list without the tests.

## 12. Test sets **[Designed]**

**RUN-110** A test set is a fixed list of cases or a rule. A rule names test objects, books and priorities, such as every High case of TO-07.

**RUN-111** A rule is read again at each use, so new cases join by themselves. A list keeps its cases until someone removes them.

**RUN-112** A test lead creates, changes and removes test sets. Removal keeps the row with its time.

**RUN-113** A typical set is the smoke test after a deployment.
