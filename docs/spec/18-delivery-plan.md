# 18. Delivery plan

This file sets the order of the build and how the agent works with the owner. The order is the order that worked in the reference, corrected where the reference had to rework a part. Each slice is one pull request, unless it says otherwise.

## 1. Before any code

| Step | What | Who | Done when |
|---|---|---|---|
| A | Fill in the target profile of [19-target-profile-template](19-target-profile-template.md). | The owner, with the agent | Every row has a value or a recorded assumption. |
| B | Create the repository of the portal, with the branches `dev` and `main`. Work lands on `dev`. `main` is what deploys. | The owner | The repository exists. |
| C | Open the QA project in YouTrack with the fields and states of [10-ticketing](10-ticketing.md). Create the service account and its token. Make a test ticket with it. | The owner | The test ticket proves every field. |
| D | Build the lab box with the database, the identity provider, a mail catcher and an S3-compatible store in containers. Run the identity provider script there. | The agent, with the owner's go | Each lab user signs in to a stub page with the right claims. |
| E | Build the mockups of the main pages, as [13-pages-and-ux](13-pages-and-ux.md), section 1 says. | The agent | The owner checked them and the remarks are in. |

## 2. Phase 0: the books **[Built]**

Phase 0 changes no code of the portal. It puts the tests of the target into the format of [03-test-library-format](03-test-library-format.md).

| Slice | What | Acceptance |
|---|---|---|
| 0.1 | Write the three catalogue files. An agent drafts the Test Object List from the book titles, the user journeys and the source evidence of each case. The shared procedures come from repeated blocks of steps. The test data comes from the conventions books. | The test lead reviewed each file. |
| 0.2 | Write the checker script, with the rules of section 8 of the format. | It runs on the library in under 10 seconds and finds every fault of a broken fixture. |
| 0.3 | Tag every case with its test objects, priority and uses. Agents propose the tags book by book on a review sheet, one table per book. The test lead reviews the sheet before the tags go into the books. | The checker passes on the whole library. The counts by priority are recorded. |
| 0.4 | Convert every value that changes between environments into a placeholder, with a table Test data where needed. Add Depends on where a book states an order. | The checker passes, with the placeholder rule on. |
| 0.5 | Set up the build that copies the library folder to the books prefix with its manifest. A script MAY stand in until the build exists. | A copy of the current commit sits in the books location. |

The reference tagged 391 cases in one day with four agents, and the owner changed few tags. The review sheet made that review fast.

## 3. Phase 1: the portal

| Slice | What | Main requirements | Acceptance |
|---|---|---|---|
| 1 | The base: settings, start-up, health, OIDC sign-in with PKCE, sessions, CSRF, roles and rights, members at first sign-in, end access, the audit, the guide page, an empty My work, Members and audit, the layering test, the first migration with the two roles and the grants. | GEN, IAM, ARC | Each lab user signs in through the real identity provider and lands with the right role. An external user with an administrator group gets the rights of a tester. |
| 2 | The import and the library: the copy reader, the parser, the checker rules, versions, withdrawals and returns, the import API and page, the library pages. | FMT, IMP | A real copy imports with the counts of the checker. A broken book is refused and keeps its earlier version. A second import of the same copy makes no version. |
| 3 | Test runs: the four parts, sources, assignment, Share, the internal-only rule, start, close, reopen, take a free case, take the newer versions, the order of work with Depends on, the exit criteria, the run page and the list, My work with cases. | RUN | The concurrency tests of the take and the close pass. Test this book leaves no empty draft when its book is refused. |
| 4 | Testing a case and the evidence: Prepare, steps, saves with history and time per member, the close rules, send steps, Prepare and Clean up to another member, the tab rule, reopen, retest, the evidence store and its checks. | EXE, EVD | A browser check covers a second tab, a sent Prepare, the keys, a pasted screenshot, a signed link, the close and a reopening. Time goes to the member who saved. |
| 5 | The target adapter, in the target's repository: ping, tenants, users and flags, with the acceptance tests of [11-environments-and-target-adapter](11-environments-and-target-adapter.md), section 7. | ENV | The 13 adapter tests pass in the target's suite. The adapter is on the development environment. |
| 6 | Test data of each run: My test data with the search, labels, the states, the start of a run's values, the run's defaults, preparers, the page Test data of a run, values kept by Prepare, the fingerprint, placeholders filled. | TD | A pick keeps only a row the search found. A user of a changed tenant shows Choose again. Two first changes write one start. |
| 7 | Tickets: the panel after a Fail, create with the six-part description, join, the fields Test Case and Test Run, the link to the change ticket, the files, the ticket list of a run. | TKT | Against a fake YouTrack: only a failed step makes a ticket, one ticket per step, a join updates both text fields, an open Critical ticket fails the exit criterion. One real ticket is created on the owner's go. |
| 8 | Exports: the xlsx and the PDF, the right Export. | REP section 6 | A formula stays text. An XML-invalid character is dropped. A long address breaks inside the PDF page. A viewer's export holds no time. |
| 9 | The results of each environment on the page Test object. | REP section 2 | An open test of a closed run shows Not finished. An older version shows Older version. |
| 10 | Environment data: the flag sweep, entries by hand, the page Environment data, the flags in Prepare with their warning, the step for staff on My test data. | TD section 6 | Two sweeps at once write one change. A slow read never overwrites a newer one. A flag never blocks a case. |
| 11 | Deployment: the deploy scripts in the infrastructure repository, the rehearsal, the box, the database, the client, the bucket, the role, the secret, the address. | OPS | The rehearsal passes. Build 1 answers on its address. A member signs in with the right role. |

**DEL-001** The reference built My test accounts before test data of each run, then reworked it when the owner found that a run must say which data it needs and who prepares it. A new implementation builds slice 6 directly in the shape of [09-test-data](09-test-data.md).

**DEL-002** The reference first kept one time per step, then moved to the time of each member. A new implementation builds the time of each member in slice 4.

**DEL-003** The reference first ordered work by priority alone, then added Depends on. A new implementation builds the order of work with Depends on in slice 3.

**DEL-004** Slices 1 to 4 follow each other. Slice 5 runs in the target's repository in parallel with slices 2 to 4. Slices 7 to 10 MAY follow in any order after slice 6.

## 4. Phase 2

| Slice | What | Acceptance |
|---|---|---|
| 12 | Ticket states read back, with the history, the gone tickets and the times of resolution and verification. | The batch split finds an unknown key alone. A deleted ticket counts as closed. |
| 13 | The reports Release readiness, Defects, Environment and test data, and Effort. | The counts match hand counts on a fixture. |
| 14 | The retest loop and the states written back. **[Designed]** | A ticket at its deployed state brings a retest to the right tester. A passed retest sets Verified. |
| 15 | Notifications in My work and by chat, with each member's switch. **[Designed]** | |
| 16 | Test sets. **[Designed]** | A rule picks up a new case on its next use. |
| 17 | Coverage and gaps. **[Designed]** | |

## 5. How the agent works with the owner

**DEL-010** The agent keeps a decision record in the repository of the portal, or in the company's documentation repository if the owner prefers. It holds:

1. The plan, with one section for each slice: what was built, the checks with their counts, what is not built, the open items.
2. The decision log: one numbered row for each decision of the owner, with the date and the owner's words.
3. The open items list: one row for each open item, never deleted. A closed row moves to a table Closed.
4. The evidence of each slice: the browser check scripts, the mutation scripts and the rehearsal files.

**DEL-011** The agent asks the owner only when the decision is the owner's and the answer changes what it does next. It gives a recommendation, not a survey of options.

**DEL-012** The agent commits, pushes, opens a pull request or merges only when the owner names that action. One approval covers one action.

**DEL-013** The agent never works on `main`. A change reaches `main` only through a pull request with a review.

**DEL-014** Every pull request names the change ticket of the portal in its title. A fix of a ticket of the QA project names that key in its commit message.

**DEL-015** The agent never reads, prints, copies or writes a secret. A secret value is written by the infrastructure owner. A command that needs a secret reads it from a file inside the command and never prints it.

**DEL-016** Every action in the cloud, on the identity provider of production, on DNS or on the edge needs the go of the infrastructure owner, for that action.

**DEL-017** The agent reports faithfully. A failed test, a skipped step and a check it could not run belong in the report.

**DEL-018** The agent uses sub-agents only for wide, independent work, such as tagging books in parallel or an independent review, gives each a complete brief, and checks its report before relying on it.

## 6. What the reference took

For planning, the reference took these times with one agent and one owner. The whole took 18 calendar days, from 17 November to 4 December 2026, with the owner's reviews in between. The times overlap a little.

| Stage | Time |
|---|---|
| Plan and decisions | 1 day. |
| Phase 0, tags of 391 cases | 1 day. |
| Mockups, four versions | 1 day. |
| Phase 1 slices 1 to 4 | 3 days. |
| Search endpoint and own accounts | 1 day. |
| Tickets and exports, with reviews | 3 days. |
| Results per environment and time per member | 2 days. |
| Deployment files, rehearsals and the first deployment | 2 days. |
| Test data of each run, flags, ticket states and four reports | 3 days. |

The reviews and their fixes took about a third of the time. They found real faults each time.
