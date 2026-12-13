# 20. Lessons learned

Every row of this file is a fault that a review, a browser check or a real tester found in the reference implementation. Each fault became a rule of this specification, cited in the last column. A new implementation that follows the rules avoids the faults. A reviewer SHOULD check each row that touches the pull request under review.

## 1. The import

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 1 | A refused book lost a case that the copy no longer held, because the import compared the copy with the library. | A refused book keeps every case it held when it was last accepted. | IMP-032, IMP-036 |
| 2 | An empty line Priority reached the database, which refused it and rolled back the whole import. | An empty tag line refuses its book, as the checker does. | FMT rule 8 |
| 3 | The report of an import read its withdrawals from the current state of each case. A later import that brought a case back changed the old report. | Write each withdrawal once in its own table, and read the report from it. | IMP-037 |
| 4 | A catalogue file that named a key twice broke a unique constraint and stopped the import with an error page. | Refuse the copy with a sentence that names the file and the key. | IMP-031, FMT-092 |
| 5 | A case that came back with the same content got no version, so no report showed it. | Record each return in its own table, also without a change. | IMP-038 |
| 6 | Three times, a new fact of the format was invented for older versions or taken from an older copy. | An older version records the fact as unknown. Fill it only from a copy that writes it. | IMP-061, IMP-062 |
| 7 | A deployment named a copy of the books that lacked a needed change. | A deployment that changes the format names the first copy that writes the new format. | IMP-063 |
| 8 | Collections were found by words in a heading and some columns by position. | Read every table by its header row, and name collections in the profile. | FMT-070, FMT-004 |
| 9 | The needs of a procedure were read from prose, ignoring alternatives after ", or". | The first sentence of Needs lists capability keys. | FMT-080 |
| 10 | The flag state was written in preconditions as well as in Uses, and the portal had to guess which precondition was about a flag. A word "switch" used as a verb freed unrelated preconditions from their tick. | Flag states live in Uses only. A precondition is always ticked. | FMT-055 |

## 2. Test runs

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 11 | Test this book left an empty draft run when its book was refused. | The run, its first source and their audit rows are one savepoint. | RUN-013 |
| 12 | Single cases that the library lacked were dropped without a word. | Keep the known keys and name the others in the answer, the audit and the page. | RUN-023 |
| 13 | Removing a source dropped a case that another source had also chosen. | Each source records the cases it chose, written once. | RUN-022 |
| 14 | A newer version that needed a privileged capability stayed with an external tester. | Read the needs again at every version change and at the start of a test. | RUN-051, RUN-063 |
| 15 | Two testers could take the same free case. | The take locks the run row. | RUN-053 |
| 16 | The list of runs counted the exit criteria without the tests. | The list and the page compute the indicator the same way. | RUN-101 |
| 17 | A run's builds could change after tests had started, so results named builds they were not tested on. | Builds are fixed at the first test. | RUN-012 |
| 18 | Work was ordered by priority alone, and 10 of 29 stated pairs ran the wrong way round. | The order of work follows Depends on and Leads into. | RUN-071 |

## 3. Testing a case

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 19 | A failed save of a step let the page go, and the tester's text was lost. | A failed save keeps the text and says so. The page waits for every save before leaving. | EXE-038 |
| 20 | A refused save kept its new status without a history row. | The status, the text and the history row are written together or not at all. | EXE-039 |
| 21 | A note saved while a mark was in flight cleared the mark when its save failed. | One save of a step at a time. | EXE-038 |
| 22 | A pasted screenshot showed nothing until the server had stored it, and a lost connection showed nothing at all. | A card with progress at once, removed with a sentence on failure. | EVD-031 |
| 23 | The time of a step went to the member who set its status last, so sent steps and handed-over cases gave the wrong time. | Keep the seconds of each member on each step. | EXE-041, REP-070 |
| 24 | Prepare read the values of the tester who started the test, not of the tester who holds the case now. | Prepare reads the values of the current tester. | EXE-010 |
| 25 | A value changed after Prepare opened, and the test kept a value the tester had not seen. | Prepare sends a fingerprint, and Start step 1 refuses when it differs. | EXE-017 |

## 4. Test data and the search

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 26 | A person in several tenants was one search row per tenant, and the pick kept the first. | The pick matches both the user and the tenant. | TD-023 |
| 27 | A user chosen in a tenant kept counting after the tester changed the tenant. | Evaluate the rule at each read, and show Choose again. | TD-025 |
| 28 | The search found drafts only by one column, and missed drafts whose text lived elsewhere. | The adapter reads text through the target's own function. | ENV, section 5.4 |
| 29 | A feature flag had no value, so Prepare blocked every case that named one. | A flag never blocks a case. It warns. | EXE-015 |
| 30 | A procedure read a platform flag from the tenant's list of flags, which can disagree. | A platform flag is checked by its availability alone. | TD-068 |
| 31 | A later import changed the defaults of a started run. | A run keeps the defaults of its start. | TD-044 |
| 32 | A closed run showed the values of a later run. | A closed run reads its source as it stood at the close. | TD-045 |
| 33 | Two first changes at once could both copy the source. | The primary key of the start table makes the second wait and copy nothing. | TD-043 |
| 34 | The pick ran the search of the target while it held the lock of the run, so a slow target held up the run. | Search before the lock. Under the lock, refuse the pick when the tenant of the search changed meanwhile or the tester lost the cases. | ARC-042 |
| 35 | A case that used a user did not count the user's tenant. | A user needs its tenant, and both are counted. | RUN-031 |
| 36 | A preparer's task stayed in My work after no case needed the account. | A task follows the cases that need it. | TD-053 |
| 37 | A bare 404 from the adapter was read as an unknown tenant, while the route did not exist yet on that environment. | Only the adapter's own error body means an unknown tenant. | ENV-060 |

## 5. Tickets

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 38 | A ticket counted only in the run that made it. | A ticket counts in every run whose steps it covers. | TKT-035 |
| 39 | Two joins at once could lose a case from the text fields. | A join locks the ticket row. | TKT-033 |
| 40 | A ticket deleted in YouTrack stayed open for ever. | A gone ticket counts as closed and shows so. | TKT-046 |
| 41 | The time to a verified fix lost each ticket the triage closed after Verified. | The time of verification stays through a resolved state. | TKT-049 |
| 42 | YouTrack refused a whole batch for one unknown key. | Split the batch until the unknown key stands alone. | TKT-045 |
| 43 | A firewall in front of YouTrack refused a POST from one HTTP library. | Use a full HTTP client and prove a create through the real path. | TKT-082 |

## 6. Exports and pages

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 44 | One character that XML 1.0 cannot hold made a whole sheet unreadable. | Drop such characters. | REP-092 |
| 45 | A long address ran off the PDF page. | Break long words where they must break. | REP-103 |
| 46 | Two testers with the same name shared one row. | Rows key on the member. | RUN-091 |
| 47 | A viewer saw the time they had kept as a tester before their role changed. | A viewer sees no time. | REP-071 |
| 48 | An open test of a closed run showed as being tested. | It shows Not finished. | REP-011 |
| 49 | Three filters ran their form by an inline handler, which the content security policy of the box refused. | No inline script or handler, enforced by a test. | UX-061 |

## 7. The base and sign-in

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 50 | The framework committed after the response, and the first page after a sign-in failed with 401 in three of five sign-ins. | Commit before the response. | ARC-040 |
| 51 | A password reset by mail reached the portal without the second factor. | Check `amr` for the code step. | IAM-005 |
| 52 | A provider setup that stopped halfway left its flow without steps for good. A later fix changed a flow that held other steps. | The script reads the flow first, adds missing steps, refuses any other flow unchanged. | IAM-017 |
| 53 | A role of the portal could hold another role through a composite. | The setup refuses composite roles. | IAM-014 |
| 54 | Groups arrived as full paths, not names. | Compare full paths. | IAM-012 |
| 55 | An administrator alone, outside the internal group, signed in as a tester. | This is right: the cap holds. The guide says to request both groups. | IAM-041 |

## 8. Deployment

| No. | What happened | Rule | Requirement |
|---|---|---|---|
| 56 | The first rollback took the empty folder of the layout for a previous build. | The rollback checks that a previous build exists and is ready. | OPS-023 |
| 57 | The first deploy scripts could not build a fresh virtual environment as the service, or would have run the application's Python as root. | The staging tree is root's and readable by the service group, and root runs nothing from it. | OPS-022, OPS-025 |
| 58 | A failure between the two renames of the swap left no live tree. | Put the live tree back, and stop when both trees exist. | OPS-024 |
| 59 | Two deployments or two migrations could run at once. | A lock per host, and one per migration. | OPS-021, OPS-013 |
| 60 | Two publishers of the same build number could both upload. | One conditional write. | OPS-020 |
| 61 | The dump before a migration could expose the owner's password on a command line. | A credential file of mode 0600, removed after use. | OPS-012 |
| 62 | A shared restart script would have tried the wrong process manager and missed the service. | The runbook names the service manager, and the rehearsal restarts through it. | OPS-028 |
| 63 | A password in the secret did not match the database, and the first deployment failed. | The runbook checks the database connection with the secret before the first deployment. | OPS-083 |
| 64 | Package downloads over one network path ran at 30 KB per second and stalled the rehearsal. | Install from a local folder of pinned wheels. | OPS-020 |
| 65 | The administrator account that the provider setup script needed was disabled on production, and the first run stopped. | The runbook checks first that the script's account can sign in. | OPS-084 |

## 9. The way of working

| No. | What happened | Rule |
|---|---|---|
| 66 | The owner found the workflow unclear on the first mockups. | A guide page, and a next step on every page of a tester. |
| 67 | The owner found the wording dry and unclear. | Direct statements in plain words, no abbreviations, no reasons. |
| 68 | The owner found, two weeks in, that a run must say which test data it needs and who prepares it. | Plan the test data of each run from the start, with its pages. |
| 69 | Reviews found real faults in nearly every pull request, including after an approval. | Every pull request gets a second review, and every fix a regression test. |
| 70 | A pull request description once gave a wrong count of the checks that passed. | Report the counts from the run, and correct a wrong count in the description. |
