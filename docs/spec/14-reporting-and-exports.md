# 14. Reporting and exports

The follow-up pages answer four questions. What does this run still need? How does each test object stand on each environment? Is the release ready? Where does testing lose time? The export of a run is its permanent record.

## 1. Who sees what **[Built]**

**REP-001** A tester reads only the runs that hold a case of theirs. Every report that covers all runs needs the right Read all runs, held by test leads, administrators and viewers.

**REP-002** Time spent is shown under the rules of section 5.

**REP-003** Each page that shows a ticket says when the tickets were last read from YouTrack.

**REP-004** Each report reads a bounded set through an index: the runs of one release, the tickets open or resolved in the period, or the tests of the period. No query runs once for each row of another.

## 2. The page Test object **[Built]**

**REP-010** The page of a test object shows each of its cases against each environment of the profile, one column for each environment.

**REP-011** Each cell holds the latest test of the case on that environment: its result, its day, the case version tested and the builds of its run. The latest test is the one that started last, so a retest counts over the test it repeats.

| Cell | When |
|---|---|
| Passed, Failed or Blocked, with the day it closed | The latest test is closed. |
| Being tested, since the day it started | The latest test is open in a running run. |
| Not finished, with the day the run closed | The latest test is open in a closed run. |
| Never run | No test on that environment. |
| Older version, beside the result | The case has a newer version than the one tested. |

**REP-012** A line that the test lead removed from its run leaves no result.

**REP-013** A cell names the tickets that cover a step of the test, and opens the test.

**REP-014** Test leads, administrators and viewers see the results. A tester sees the cases without results.

## 3. Release readiness **[Built]**

**REP-020** The page opens on the newest release of a test run, with a dropdown for the others.

**REP-021** It shows the runs of the release with the indicator of their exit criteria, computed as the list of runs computes it.

**REP-022** It shows the open tickets of those runs by priority.

**REP-023** It lists the Critical and High cases of those runs that have not passed, one line for each case in each run.

**REP-024** A tile counts those cases for each environment of the runs, the environment closest to production first. In one environment a case has passed when its latest test in a run of that environment passed.

**REP-025** The page informs the product owner. It never says that a release is ready.

## 4. Reports of phase 2

### 4.1 Defects **[Built]**

**REP-030** The page covers the open tickets, and the closed tickets resolved or gone in the last 30 days, by test object, subsystem, priority and state.

**REP-031** It shows the middle time from a new ticket to Verified, over the tickets first seen Verified in the last 30 days, whatever their state now. A ticket that the triage closed as Done after Verified therefore counts. A ticket Verified before the first read counts from that read.

**REP-032** It shows the share of tickets opened again. A ticket counts as opened again when the portal saw it move from a fixed state to an open state that is not fixed. A fixed state is a deployed state, Verified or a resolved state. The share counts among the tickets ever seen in a fixed state. The history starts with the first read.

**REP-033** It counts the tickets of the type Wrong test case for each book whose cases they cover.

**REP-034** The age of a gone ticket runs to the read that found it gone.

### 4.2 Environment and test data **[Built]**

**REP-040** The page covers the last 30 days, by day in UTC, for each environment.

**REP-041** It counts the steps blocked because the environment was down. A step counts once, on the first day in the period that a save marked it so, even when a later save changed it. A test blocked in Prepare for that reason counts once, on the day of the block.

**REP-042** It lists the newest 100 clean-up notes of open tests and of tests closed in the last 30 days.

### 4.3 Effort **[Built]**

**REP-050** The page covers a period of 30, 90 or 365 days. It opens for every member who executes.

**REP-051** For each tester it shows the cases, the steps and the time. Cases are the cases the member tested, so a retest counts its case once. Steps are the steps whose status the member set last in their own tests. Steps for others are those in the tests of another tester, such as sent steps. The time is the time the member kept on any of these tests.

**REP-052** It shows the usual time of each case: the middle time of its closed tests in the period that passed or failed, with the time of every member. A blocked test stopped early, so it does not count. The title and the steps are those of the newest version tested. The test lead uses it to estimate a new run.

**REP-053** Test leads and administrators see every tester and the usual times. A tester sees only their own row. A viewer does not open the page.

### 4.4 Coverage and gaps **[Designed]**

**REP-060** The page shows the test objects without a case, the cases that never ran, the cases not run since their last version, and the Critical cases not yet run on the environment closest to production for a release.

## 5. Time spent **[Built]**

**REP-070** The portal keeps the seconds of each member on each step result, as [07-execution](07-execution.md) says. The time of a step is the sum of its rows. The time of a case is the sum of its steps. The time of a tester is the sum of their rows.

**REP-071** Test leads and administrators see the time of every tester. A tester sees their own time. A viewer sees no time, not even the time they kept as a tester before their role changed.

**REP-072** A member who holds no case of a run but spent time on a step, such as the receiver of sent steps, gets a row of their own with the time.

## 6. The exports **[Built]**

**REP-080** The record of a test run is its export. The portal writes nothing into the library repository.

**REP-081** Test leads, administrators and viewers export. A tester gets the page Not allowed.

**REP-082** The page of a started run shows Export PDF and Export xlsx to each member who may export.

**REP-083** Both files are built from one record of the run. The record is gathered in the domain layer, and only the writing happens in the web layer.

**REP-084** An export is a read and leaves no audit row.

**REP-085** The files are written in a worker thread, so a long PDF does not hold up other requests. At most two PDFs are written at a time.

### 6.1 The xlsx

**REP-090** The xlsx has four sheets:

| Sheet | Rows |
|---|---|
| Run Info | The name, the environment, the builds, the release, the ticket, the dates, the exit criteria and the counts. |
| Test Cases | One row for each line: key, title, book, priority, test objects, tester, result, number of tests, version, and time for those who see time. |
| Test Steps | One row for each step result of every test of every case, retests included: case, test number, step, action, expected result, status, reason, what the tester saw, note, status set by, files, and time for those who see time. |
| Tickets | One row for each ticket that covers a step of the run: key, summary, priority, state, type, subsystem, the steps it covers and the time of the last read. |

**REP-091** Every text that a person typed goes into a cell as text. A value such as `=HYPERLINK(...)` stays a string and never becomes a formula.

**REP-092** Every character that XML 1.0 cannot hold, such as U+0001 or U+FFFE, is dropped. One such character makes a whole sheet unreadable.

**REP-093** Times are in UTC, and the column headings say so.

### 6.2 The PDF

**REP-100** The PDF holds the summary of the page of the run, the testers and the tickets. Then come the failed steps of the latest test of each case, with their pictures. An earlier test that a retest replaced stays only in the xlsx.

**REP-101** The PDF is rendered from an HTML page. The renderer fetches nothing from the network or the disk. It gets only the pictures of the record, through a scheme of the portal's own, such as `qa-file:`.

**REP-102** Each picture is checked by an image library and resized to at most 1,400 pixels on its longest side. The PDF shows at most 100 pictures. A file that is not a picture, or that the library cannot read, is listed by its name with a link to the portal.

**REP-103** A long word breaks where it must, so no text runs off the page. Headings and short values stay whole.

**REP-104** A file that the tester took away is in neither export.

**REP-105** The time of each tester appears only in the exports of test leads and administrators. A viewer gets the same files without time.
