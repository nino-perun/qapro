# 02. Vocabulary

Each term has one meaning in this specification, in the code and on the pages. The code uses the identifier in the second column. A page uses the term in the first column, in plain words.

## 1. The library

| Term | Code name | Meaning |
|---|---|---|
| Library | `library` | Everything the portal imported from the books: books, test cases, test objects, shared procedures and test data items. |
| Library repository | - | The git repository where the books are written. The master of every test case. |
| Library folder | - | The folder of the library repository that holds the books and the three catalogue files. |
| Copy | `copy` | The library folder at one commit, placed in object storage or in a folder, with its manifest. The import reads one copy at a time. |
| Manifest | - | The file `qa-copy.json` at the root of a copy. It names the commit, its message and its time. |
| Import | `book_import` | One run of reading a copy into the library. It records the copy, the commit, who started it and the outcome. |
| Book | `book` | One markdown file that gathers test cases written and read together. Each case has one home book. |
| Conventions book | `book.reference = true` | A book without test cases. It holds conventions that the other books share. The portal shows it as a reference page. |
| Collection | `collection` | A group of books, such as the books of one product area. A collection is a top-level folder of the library. The target profile names them. |
| Test case | `test_case` | The unit of the library. It holds its verified item, test objects, priority, uses, preconditions, test data, steps, postconditions and source evidence. Its identifier never changes, also when it moves to another book. |
| Case version | `case_version` | The content of a test case at one import. A new version appears only when the content changed. A version is never changed afterwards. |
| Step | `step` | One numbered row of a case: an action and an expected result. |
| Verified item | `verifies` | What the case proves, written in the line Verifies. |
| Priority | `priority` | How much harm a failure of the case would do: Critical, High, Normal or Low. |
| Test object | `test_object` | A grouping of the test cases that touch one domain of the target, such as Sign-in or Billing. A case belongs to one test object at least, and may belong to several. |
| Cross-cutting test object | - | A test object that cuts across domains, such as Access control. A case that names one also names a domain test object. |
| Test Object List | - | The list of all test objects, with their cases. Written TOL for short in the catalogue only. |
| Default subsystem | `test_object.subsystem` | The value of the field Subsystem that a ticket from a case of this test object proposes. |
| Shared procedure | `shared_procedure` | A block of steps written once and used by several cases, such as "Turn a flag on for one account". |
| Capability | `capability` | Something a person needs to run a case or a procedure, such as a browser or a database session. The target profile lists them. |
| Privileged capability | - | A capability that only internal members may hold, such as a database session or a server session. A case that needs one goes to internal members only. |
| Test data item | `test_data_item` | A shared test account or a feature flag that cases use, defined in the catalogue file of test data. |
| Test account | `test_data_item.kind = 'account'` | A test data item that stands for an identity in the target application: a tenant, a user of a tenant, a staff identity, or an identity that is new for each run. |
| Tenant | `tenant` | The unit of the target application that owns data, such as a company, an organisation or a workspace. The target profile names it. |
| User | `user` | A person who signs in to the target application and belongs to one or more tenants with a role. Never a member of the portal. |
| Feature flag | `test_data_item.kind = 'flag'` | A test data item that stands for a switch of the target application, which is on or off for a tenant or for the whole platform. |
| Uses | `case_use` | The test accounts, shared procedures and feature flags that a case names in its line Uses. |
| Placeholder | - | A name in braces in a step, such as `{owner_account}`. The portal replaces it with a value of the test data. |
| Depends on | `depends_on` | The cases that must pass before this case, named in the line Depends on. |
| Leads into | `leads_into` | The cases that run after this case. Each of them depends on it. |
| Withdrawn | `withdrawn_import_id` | The mark of a case, book, test object, procedure or item that a later copy no longer holds. Nothing is deleted. |

## 2. Test runs

| Term | Code name | Meaning |
|---|---|---|
| Test run | `test_run` | A selection of test cases from any books, with one purpose, one environment and one set of builds. Its states are Draft, Running and Closed. |
| Release | `test_run.release` | The release that a test run serves, in the pattern of the target profile, such as `26.12`. |
| Change ticket | `test_run.ticket` | The feature or maintenance ticket whose change a test run tests. |
| Build | `test_run_build` | The build number of one component of the target, such as the API build 86. A test run names one build for each component. |
| Source | `test_run_source` | One line of the selection of a run: a book, a test object or single cases, narrowed by priority, with a reason. |
| Run line | `test_run_line` | One case of a test run, with the case version it keeps and its tester. Pages call it a case of the run. |
| Free case | - | A run line without a tester in a running run. A tester may take it. |
| Order of work | - | The order in which a tester's cases appear: Critical first, then by book and case number, and a case moves before the cases that depend on it. |
| Exit criteria | `exit_*` | The conditions that a test run shows as an indicator, such as "Every Critical case passed". |
| Test set | `test_set` | A saved selection of cases, as a fixed list or a rule. **[Designed]** |

## 3. Testing a case

| Term | Code name | Meaning |
|---|---|---|
| Execution | `execution` | One test of one case of a test run by one tester. Pages call it a test. A retest is a further execution of the same run line. |
| Prepare | `prepare` | Part 1 of a test: the needs, the test data, the flags and the preconditions. |
| Steps | `steps` | Part 2 of a test: one step at a time. |
| Clean up | `clean_up` | Part 3 of a test: the postconditions. |
| Close | `close` | Part 4 of a test: the check of each step and the result. |
| Step result | `step_result` | The status of one step in one execution, with what the tester saw, a note and who executed it. |
| Status | `status` | Not run, Passed, Failed, Blocked or Not applicable. |
| Block reason | `blocked_reason` | Why a step or a case is blocked: an earlier step failed, a precondition was lost, the environment is down, test data is missing, or no access. |
| Actual result | `actual` | What the tester saw at a step. |
| Result | `result` | The outcome of a closed execution: Passed, Failed or Blocked. It comes from the steps. |
| Step change | `step_change` | One saved change of a step result. Written once, so the history keeps every change. |
| Step time | `step_time` | The seconds that one member spent on one step result. |
| Sent step | `sent_step` | Consecutive steps, or Prepare, or Clean up, that a tester passed to another member. That member executes them and sends them back, or gives them back with a reason. |
| Evidence | `evidence` | A file that shows what a step did, such as a screenshot, a recording, a PDF or a text file. |
| Files confirmation | `files_confirmed_at` | The tester's confirmation, once per execution, that the files show no password, no token and no customer data. |
| Held case | `tab_token` | A test that one browser tab of its tester changes. Another tab opens it read-only. |
| Retest | - | A new execution of the whole case in the same run, which shows the earlier results beside each step. |

## 4. Test data

| Term | Code name | Meaning |
|---|---|---|
| Environment | `environment` | A deployment of the target application where tests run, such as the lab, development or user acceptance. The target profile lists them. |
| Reachable environment | - | An environment whose target adapter the portal can call. On another environment, values are entered by hand. |
| Default value | `test_data_value` | The value of a shared test account on one environment, from the catalogue file of test data. |
| Own value | `own_value` | A value that one tester keeps for one test account in one test run: a tenant or a user picked by a search, or a label. It replaces the default for that tester in that run. |
| Label | `own_value.kind = 'label'` | A short text that a tester types for an account the portal does not search, such as a staff identity. Never an address, a password or a key. |
| Run data start | `run_data_start` | How the values of one tester in one run started: from the tester's previous run on the environment, or from the defaults. |
| Preparer | `run_data_preparer` | The member whom the test lead named to prepare one test account of a run. |
| Execution value | `execution_value` | A value that a test used, as Prepare read it. Written once. |
| Flag setting | `flag_setting` | The setting of a feature flag on one environment, as the portal read it or a test lead entered it. |
| Flag state | `flag_tenant_state` | Whether a flag is on or off for one test tenant, as the portal read it. |
| Target adapter | - | The read-only endpoint that the target application exposes for the portal, one per environment. |
| Test account registry | - | The table of the target application that marks which tenants and users exist for tests. The adapter finds only those. |

## 5. People and access

| Term | Code name | Meaning |
|---|---|---|
| Member | `member` | A person who signed in to the portal at least once. |
| Role | `role` | Administrator, test lead, tester or viewer. It comes from the identity provider. |
| Right | `Right` | One permission, such as Execute or Export. A role grants a set of rights. |
| Internal member | `works_for = 'internal'` | A member in the internal group of the identity provider. |
| External member | `works_for = 'external'` | Every other member. Always a tester at most. |
| End access | `member.state = 'ended'` | A test lead or an administrator stops an external member from signing in. Nothing is deleted. |
| Audit row | `audit_row` | Who changed what and when. Written once. |

## 6. Tickets

| Term | Code name | Meaning |
|---|---|---|
| QA project | `<QA project>` | The YouTrack project where tickets of failed steps live. It is separate from the project of production defects. |
| Ticket | `ticket` | A YouTrack issue in the QA project that the portal created from a failed step. The portal keeps the key that YouTrack returned. |
| Join | `ticket_step.link = 'joined'` | Adding the fault of another failed step to an open ticket, as a comment with its files. |
| Triage | - | The person who receives a new ticket, sets its final priority and decides its fate. |
| Resolved state | - | A ticket state that ends the work, such as Done or Duplicate. |
| Verified | - | The state that a passed retest sets. An open state, which the triage closes. |
| Gone ticket | `ticket.gone_at` | A ticket that YouTrack no longer holds in the QA project. It counts as closed. |
| Wrong test case | - | The ticket type for a fault of the book rather than the target. |

## 7. Words the pages never use

1. The pages never say "armed". A thing is ready.
2. The pages never show whether a member is external, except on the page Members and audit.
3. The pages never show an internal number of the target application to a tester. A tester picks a row by a search.
4. The pages write the names of environments, durations and versions in full.
