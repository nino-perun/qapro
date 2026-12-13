# 07. Testing a case

A tester tests one case of a running test run in four parts: Prepare, Steps, Clean up and Close. The portal calls this an execution, and the pages call it a test.

## 1. Starting and resuming **[Built]**

**EXE-001** Only the tester of a run line may start its test, and only while the run is running.

**EXE-002** The first press Start makes an execution with number 1, the case version of the line, and one step result in status Not run for each step of that version.

**EXE-003** A later press resumes the open execution at its next part: Prepare when Prepare has not passed, otherwise the first step without a status, otherwise Clean up.

**EXE-004** Before a test starts or resumes, the portal reads again what the case version needs. When it now needs a privileged capability and the tester is external, the line loses its tester and the start is refused with a sentence that names the case.

**EXE-005** The header of every part names the test run, its environment, its builds and the place of the case in the run, such as "case 3 of 9". Below it the case shows its key, title, book, test objects, priority and verified item.

**EXE-006** A line at the top shows the four parts and marks the current one. Under it a blue line Now says what to do on this screen. After a failed step the line is red.

## 2. Prepare **[Built]**

```
┌─ 26.12 retest · Development · API 86 / app 31 ──────────── case 3 of 9 ─┐
│ TC-37-04 The editors refuse a colleague's draft   TO-08 · TO-10 · High  │
│ ● Prepare   ○ Steps   ○ Clean up   ○ Close the case                     │
│ Now: Check each precondition, then press Start step 1.                  │
├──────────────────────────────────────┬──────────────────────────────────┤
│ What this case needs                 │ Test data on Development          │
│   A browser                          │   ACC-OWNER  Rao Test Studio      │
│                                      │   ACC-MEMBER Asha Rao             │
│ Browser  [Chrome 131 on Linux    ]   │   draft_b1   [search: words  ▾]   │
│                                      │                                  │
│ Preconditions                        │ Flags                            │
│ ☐ 1 The draft B1 and post B2 exist.  │   draft_guardrails_v1            │
│ ☐ 2 You are signed in as ACC-MEMBER. │   expected on · on, read 10:42   │
│                                      │                                  │
│ [Start step 1]  [A precondition does not hold]  [I cannot do this part] │
└──────────────────────────────────────┴──────────────────────────────────┘
```

**EXE-010** Prepare shows what the case needs, its test data with the values of this tester on the environment of the run, its feature flags and its preconditions. This tester is the member who holds the case now, not the member who started the execution.

**EXE-011** The portal fills in the browser and its version from the browser itself. The tester confirms or changes them. At most 120 characters.

**EXE-012** Each precondition is a checkbox. Start step 1 needs every box ticked.

**EXE-013** A precondition that does not hold blocks the case with one of four reasons: a precondition was lost, the environment is down, test data is missing, or no access. A note is optional. No step runs, and the execution closes with the result Blocked.

**EXE-014** A test account without a value for this tester on this environment blocks the case. Prepare names the account and links to My test data of the run.

**EXE-015** A feature flag never blocks a case. Prepare shows each flag with the state the case expects and the state the portal read for the tester's tenant. When they differ, Prepare says so in one sentence, such as "Flag `member_export_v1` is expected to be off but is on. You may start the test, but its result may be wrong." [09-test-data](09-test-data.md), section 6 has the full rules.

**EXE-016** Prepare reads the flags again for the tester's tenant when it opens, for at most 3 seconds. A failure keeps the last read and never stops Prepare.

**EXE-017** Prepare MUST send a fingerprint of the test data and the flags that it showed. When a value or a flag changed since the page opened, Start step 1 refuses and asks the tester to open the page again. A test keeps only what the tester saw.

**EXE-018** Start step 1 writes the values of the test data into the execution values and the flags with their warning into the execution flags, both written once.

**EXE-019** A case waits while a case it depends on has not passed in its run. Prepare says so and names the case. The wait warns and blocks nothing.

**EXE-020** A tester who cannot make the preconditions hold, or cannot find a value, presses I cannot do this part. That sends Prepare to another member, as section 5 says.

## 3. The steps **[Built]**

```
┌────────────┬─────────────────────────────────────────────────────┐
│ Prepare  ✓ │ Step 4 of 8                                         │
│ 1 Passed   │ ACTION   Open https://dev.example.com/2353/planner  │
│ 2 Passed   │          Press **Approve** (`planner-approve`)      │
│ 3 Failed   │ EXPECTED The draft shows the mark **Approved**      │
│ 4 ▶        ├─────────────────────────────────────────────────────┤
│ 5 ·        │ [P]assed [F]ailed [B]locked [N]ot applicable        │
│ 6 ·        │ What you saw [________________________________]     │
│ 7 ·        │ Files [paste · drop · choose]   ▣ shot-1.png        │
│ 8 ·        │ Note  [________________________________]            │
│ Clean up   │ [I cannot do this step]   ← Previous   Next step →  │
└────────────┴─────────────────────────────────────────────────────┘
```

**EXE-030** The screen shows one step at a time, at full size. A side rail lists Prepare, each step with its status, and Clean up. The tester may open any step from the rail.

**EXE-031** The action and the expected result show with their markdown rendered. Placeholders are replaced with the values of the execution. A value that is a web address of the environment becomes a link that opens in a new tab.

**EXE-032** A literal value in backticks and a block of code each carry a copy button.

**EXE-033** The test data of the case stands in a column on the right of each step, on a wide screen. On a narrow screen it folds under the step.

**EXE-034** A step has one of five statuses:

| Status | Key | What the tester saw | Files | Other |
|---|---|---|---|---|
| Not run | - | - | - | The start of every step. |
| Passed | P | Optional | Optional, unless the run requires a file on every step | None. |
| Failed | F | Required | At least one | Then the ticket panel, section 4. |
| Blocked | B | Required | At least one | A reason from the list of five. |
| Not applicable | N | Not needed | Not needed | A note that says why. |

**EXE-035** The five reasons for Blocked are: an earlier step failed, a precondition was lost, the environment is down, test data is missing, and no access.

**EXE-036** The keys P, F, B and N set the status when focus is not in a text field. Enter opens the next step. Ctrl+V pastes a screenshot from the clipboard as a file of the step. The four buttons show their key.

**EXE-037** Each field saves itself when the tester leaves it, and a status saves when it is set. The requirements of a status are checked at the close, not at each save, so a tester can mark Failed and then type.

**EXE-038** The page MUST send one save of a step at a time and queue the next. A save that fails MUST keep the text in the field and say so. The page MUST wait for every save before it leaves, and the browser asks before closing a page with an unsaved field. The reference lost text twice before these three rules.

**EXE-039** A refused save MUST NOT keep its new status. The status, the text and the history row are written together or not at all.

**EXE-040** Each save writes a step change row with the status, the reason, what the tester saw and the note, written once. The history of a step shows every change with its member and time.

**EXE-041** Each save adds the seconds the step was on screen since the last save to the step time of the member who saved, at most 3,600 seconds for one save. One statement adds it, so two saves at once lose nothing.

**EXE-042** A step result names the member who set its status last, and the tester who sent it when it was sent.

**EXE-043** A step whose test data has a produced value shows a field for it. The value goes into the placeholders of the later steps and into the execution values. **[Designed]**

**EXE-044** A step holds at most 20 files. Section 4 of [08-evidence](08-evidence.md) says how a file is added.

**EXE-045** While the execution is open, the tester may go back and change any step. The history keeps every change.

## 4. After a failed step **[Built]**

**EXE-050** After a Fail the page shows a panel with three ways: create a ticket, add the fault to an open ticket, or decide later. [10-ticketing](10-ticketing.md) describes the first two.

**EXE-051** The tester then continues with the next step, or blocks the remaining steps. Blocking sets every later step that is Not run to Blocked with the reason "An earlier step failed".

**EXE-052** A fault left for later shows on the page of the run and in the close of the test, until a ticket covers it or the tester confirms that no ticket is needed.

**EXE-053** A blocked step creates no ticket. It goes to the test lead through the page of the run and its next-step card.

## 5. Sending steps to another member **[Built]**

Not every tester can open a database session or a shell on a server. Send step to passes the work to someone who can.

**EXE-060** The tester presses I cannot do this step and chooses consecutive steps, the member who receives them and a note. The portal keeps no list of who can do what, so the tester chooses the member.

**EXE-061** The receiver MUST hold the right Execute, as a tester, test lead or administrator. A viewer cannot receive steps. The receiver is never the sender.

**EXE-062** The sent steps show in the rail as being with that member. The tester may work on another case meanwhile.

**EXE-063** The receiver finds the steps in My work. Their page shows the case read-only, the sent steps, the test data of the execution and the note.

**EXE-064** The receiver executes the steps in order and records each result under the rules of section 3. The receiver confirms the files once for the sent steps. The receiver sends them back together, and the portal tells the tester.

**EXE-065** The receiver MAY give the steps back unexecuted, with a reason. The steps return to the tester as they were.

**EXE-066** Prepare and Clean up are sent the same way. The receiver makes each condition hold and ticks it before sending the part back. For Clean up the receiver MAY write the note to the test lead instead.

**EXE-067** The case closes only when no part waits with another member.

**EXE-068** The receiver's time on the steps goes to the receiver's own step time rows. The page of the run gives the receiver a row of their own, even without a case.

**EXE-069** The receiver of sent steps MAY create or join a ticket from a step they failed. **[Designed]** The reference allowed it through the same endpoint but showed no panel on that page.

## 6. Clean up and Close **[Built]**

**EXE-070** Clean up shows each postcondition as a checkbox. The tester ticks each one, or writes a note to the test lead that says what could not be undone. Test data gets no dirty mark.

**EXE-071** The note to the test lead shows on the page of the run and on the report Environment and test data.

**EXE-072** Close checks each step against the table of section 3. A failing check names the step and what it lacks, such as "Step 3 is Failed and holds no file." The tester fixes it and presses Close again.

**EXE-073** The result of the case comes from its steps. A Failed step makes the case Failed. Otherwise a Blocked step makes it Blocked. Otherwise the case passed. A step still Not run blocks the close with a sentence.

**EXE-074** After the close, the next case of the tester waits on a dark card with the button Start. The clean-up page of a closed test shows the time of every member on it.

## 7. One tab changes a test **[Built]**

**EXE-080** One browser tab changes a test. Each change carries the token of its tab in a header, such as `X-<Prefix>-Tab`. The token matches `^[A-Za-z0-9_-]{16,64}$`.

**EXE-081** The open page tells the portal every 30 seconds that it is open. A tab not seen for 90 seconds lets go of the test.

**EXE-082** Another tab of the same tester opens the test read-only, with the button Edit in this tab, which moves the test there. The first tab then becomes read-only at its next call.

**EXE-083** A request without a tab token is refused while a tab holds the test.

## 8. Closed tests, reopening and retests **[Built]**

**EXE-090** A closed test is read-only.

**EXE-091** A test lead MAY reopen a closed test. The audit names who did it. The test resumes where its steps say.

**EXE-092** Test again starts a retest: a new execution of the whole case on the same line, with the next number. It starts at Prepare.

**EXE-093** A retest shows the earlier actual result and files beside each step.

**EXE-094** The latest execution of a line is the one that started last. A retest therefore counts over the test it repeats, in every page and export.

**EXE-095** Take the newer versions leaves a line that has a test alone.

**EXE-096** An open test of a closed run is read-only until a test lead reopens the run. Pages show it as Not finished, with the day the run closed.

## 9. The audit of a test **[Built]**

**EXE-100** Every change of a test leaves one audit row, except the save of a step field. A field saves each time the tester leaves it, so its history lives in the step change table instead.

**EXE-101** The audit codes of a test include: started, resumed, prepared, blocked in Prepare, files confirmed, file added, file taken away, steps sent, steps back, steps given back, cleaned up, closed, reopened, retest started, tab moved.

## 10. The endpoints of a test **[Built]**

| Method and path | What it does |
|---|---|
| `GET /tests/{id}` | Redirect to the part that is next. |
| `GET /tests/{id}/prepare` | Part 1. |
| `GET /tests/{id}/steps/{n}` | One step. |
| `GET /tests/{id}/clean-up` | Parts 3 and 4. |
| `GET /sent-steps/{id}` | The page of the receiver. |
| `GET /files/{id}` | A file, through a signed link of five minutes. |
| `POST /api/v1/test-run-lines/{id}/test` | Start or resume. |
| `POST /api/v1/tests/{id}/prepare` | Pass Prepare and start step 1, with the fingerprint. |
| `POST /api/v1/tests/{id}/block` | Block in Prepare, with a reason. |
| `POST /api/v1/tests/{id}/steps/{n}` | Save the fields of a step. |
| `POST /api/v1/tests/{id}/steps/{n}/files` | Add a file. The body is the file. |
| `POST /api/v1/tests/{id}/confirm-files` | The files confirmation. |
| `POST /api/v1/tests/{id}/send` | Send steps, Prepare or Clean up. |
| `POST /api/v1/tests/{id}/clean-up` | Tick the postconditions or write the note. |
| `POST /api/v1/tests/{id}/close` | Close. |
| `POST /api/v1/tests/{id}/reopen` | Reopen, test leads only. |
| `POST /api/v1/tests/{id}/tab` | The heartbeat of the tab, every 30 seconds. |
| `POST /api/v1/files/{id}/withdraw` | Take a file away. |
| `POST /api/v1/sent-steps/{id}/back` | Send the steps back. |
| `POST /api/v1/sent-steps/{id}/give-back` | Give them back with a reason. |

Every POST carries the CSRF header. A fetch from the page script gets JSON, with a sentence in `detail` on refusal, which the script shows in a toast.
