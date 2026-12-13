# QA Portal: a specification for building a web application that runs manual test books

This folder specifies a web application that leads people through manual tests. Testers follow test cases step by step, record results and evidence, and raise defects in YouTrack. An agent can build the application from this folder alone.

The specification is derived from a working reference implementation. That implementation was built for one product in November and December 2026, in about 20 pull requests. Everything that tied it to that product is removed here, apart from a few cases in [03-test-library-format](03-test-library-format.md) that show the format. The worked examples use a fictional product. What remains is the reusable core, and a template for the particulars of a new target application.

## 1. Who reads this

| Reader | What to read |
|---|---|
| The owner of a new implementation | This file, [01-overview](01-overview.md), [19-target-profile-template](19-target-profile-template.md) and [18-delivery-plan](18-delivery-plan.md). |
| The coding agent that builds the portal | Every file, in the order of section 3. Then the filled-in target profile. |
| The test lead of the target application | [03-test-library-format](03-test-library-format.md) and [09-test-data](09-test-data.md). They say how the tests are written. |
| A reviewer of a pull request | The file that the pull request implements, and [17-quality-and-testing](17-quality-and-testing.md). |

## 2. The two halves

The specification separates what every implementation shares from what each target application decides.

| Generic, decided here | Particular, decided in the target profile |
|---|---|
| The concepts: library, books, test cases, test objects, shared procedures, test data, test runs, executions, step results, evidence, tickets. | The name of the portal, its address and its look. |
| The authoring format of the books and the rules of the import. | The identifier patterns, if the defaults do not suit. |
| The life of a test run, its exit criteria and its reports. | The list of environments, and which of them the portal can reach. |
| The execution screen, its statuses, the evidence rules and the time records. | The capabilities a tester may need, such as a database session. |
| Preconditions, postconditions and the clean-up duty. | The test accounts, their kinds and how each one is made. |
| The roles, the rights and the internal or external mark. | The target adapter: how the portal searches test accounts and reads flags in the target. |
| The integration with YouTrack, and the shape of the QA project there. | The YouTrack address, project, fields and values. |
| The architecture, the layering rules, the security rules and the quality bar. | The programming language and framework, the hosting and the deployment pipeline. |

The file [19-target-profile-template](19-target-profile-template.md) lists every particular. The owner fills it in before coding starts. An agent never guesses a particular. It asks the owner, or it records an assumption in the profile and marks it as an assumption.

## 3. The files

| No. | File | What it specifies |
|---|---|---|
| 01 | [overview](01-overview.md) | Purpose, actors, the main flows, the scope and the maturity markers. |
| 02 | [vocabulary](02-vocabulary.md) | Every term, with one meaning each. |
| 03 | [test-library-format](03-test-library-format.md) | How books, cases and the catalogue files are written in markdown. The rules a book must pass. |
| 04 | [import](04-import.md) | How a copy of the library reaches the portal and becomes versions. |
| 05 | [data-model](05-data-model.md) | Every table, column, constraint and grant. |
| 06 | [test-runs](06-test-runs.md) | Building, assigning, starting, closing and reopening a test run. The order of work and the exit criteria. |
| 07 | [execution](07-execution.md) | Testing one case: Prepare, Steps, Clean up and Close. Sending steps to another member. Retests. |
| 08 | [evidence](08-evidence.md) | Files of a step: types, checks, storage, signed links and retention. |
| 09 | [test-data](09-test-data.md) | Shared test data, each tester's own test data in a run, placeholders and environment flags. |
| 10 | [ticketing](10-ticketing.md) | Defects in YouTrack: the QA project, creating and joining tickets, reading states back, the retest loop. |
| 11 | [environments-and-target-adapter](11-environments-and-target-adapter.md) | Environments, and the contract of the endpoint that the target application exposes to the portal. |
| 12 | [identity-and-access](12-identity-and-access.md) | Sign-in by OIDC, sessions, CSRF, roles, rights, the internal or external mark and the audit. |
| 13 | [pages-and-ux](13-pages-and-ux.md) | Every page, the navigation, the wording rules and the next-step guidance. |
| 14 | [reporting-and-exports](14-reporting-and-exports.md) | The follow-up pages and the PDF and xlsx exports. |
| 15 | [architecture](15-architecture.md) | Layers, settings, start-up, background work, concurrency and security headers. |
| 16 | [deployment-and-operations](16-deployment-and-operations.md) | Database roles, migrations, artefacts, rollback, storage and secrets. |
| 17 | [quality-and-testing](17-quality-and-testing.md) | The checks, the test layers, mutation checks, browser checks and reviews. |
| 18 | [delivery-plan](18-delivery-plan.md) | The phases and slices in build order, each with acceptance criteria. How the agent works with the owner. |
| 19 | [target-profile-template](19-target-profile-template.md) | The particulars of one target application, to fill in. |
| 20 | [lessons-learned](20-lessons-learned.md) | The faults that reviews found in the reference implementation, each turned into a rule. |
| - | [examples/](examples/) | A sample library with books and catalogues, a copy manifest and the target adapter contract. |

## 4. How to read a requirement

Each file states its requirements as numbered items with an identifier, such as **RUN-014**. The prefix names the file. Tests and pull requests cite the identifiers. The specification holds 632 requirements.

| Prefix | File | Prefix | File |
|---|---|---|---|
| GEN | 01 overview | ENV | 11 environments and target adapter |
| FMT | 03 test library format | IAM | 12 identity and access |
| IMP | 04 import | UX | 13 pages and UX |
| DM | 05 data model | REP | 14 reporting and exports |
| RUN | 06 test runs | ARC | 15 architecture |
| EXE | 07 execution | OPS | 16 deployment and operations |
| EVD | 08 evidence | QA | 17 quality and testing |
| TD | 09 test data | DEL | 18 delivery plan |
| TKT | 10 ticketing | | |

The words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY have the meaning of RFC 2119. MUST is a rule the build cannot skip. SHOULD is a rule the owner may waive with a recorded reason. MAY is a free choice.

Each section carries a maturity marker:

| Marker | Meaning |
|---|---|
| **[Built]** | The reference implementation built it, reviewed it and runs it. The rules come from working code. |
| **[Designed]** | The owner of the reference decided it, but it was not built there. The rules are complete, but no code has proven them. |
| **[New]** | This specification adds it. It replaces a heuristic of the reference that was tied to its product. |

A value in angle brackets, such as `<QA project>`, comes from the target profile.

## 5. How an agent starts

1. Read every file of this folder in the order of section 3.
2. Read the filled-in target profile. If it is missing, give the owner the template and stop.
3. Read [18-delivery-plan](18-delivery-plan.md) and propose the first slice to the owner.
4. Keep a decision log and an open-items list in the repository of the portal, as section 5 of the delivery plan says.
5. Build slice by slice. Each slice is one pull request that passes the checks of [17-quality-and-testing](17-quality-and-testing.md).

Written on 5 December 2026.
