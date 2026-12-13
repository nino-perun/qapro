# 17. Quality and testing

The portal records the quality of another application, so its own must be beyond doubt. The reference reached about 770 unit tests and 195 database tests, and every rule had a test that failed when the rule was undone. This file is the bar for every slice.

## 1. The checks **[Built]**

**QA-001** One command runs the cheap checks, in the order that fails cheapest first: the linter, the strict type checker and the unit tests. It needs no database, no identity provider and no network. In the reference it was `make check`.

**QA-002** A second command runs the integration tests against a real database of the same engine and major version as production. It refuses to run without the address of a throwaway database.

**QA-003** A pull request is ready only when both commands pass on the development box, and the browser check of its pages passes. The pull request states the counts.

**QA-004** Coverage is reported and never gated. A gate on coverage rewards tests that run code without checking it.

## 2. The layers of tests **[Built]**

| Layer | What it proves | Uses |
|---|---|---|
| Unit | Every rule of the domain, the parser and the checker, the settings, the roles, the routes with fakes. | Pure values and fakes of the database, the identity provider, YouTrack, the adapters and the storage. |
| Integration | The queries, the grants, the constraints, the migrations up and down, the transactions and every concurrency rule of [15-architecture](15-architecture.md), section 7. | A real database, rebuilt with the migrations for each run. |
| Storage | A file written to the S3-compatible store of the lab and read back through its signed link. | The lab store. |
| Browser | The pages of a slice, driven in a real browser at 1,360 and 390 pixels. | A small server on the test database with fakes of the outside, or the lab installation. |
| Lab | Sign-in through the real identity provider for each lab user, the import of a real copy, the pages of each role. | The lab installation. |
| Rehearsal | The deploy scripts and the identity provider script. | Containers. |

**QA-010** The unit tests MUST include:

1. The layering test of [15-architecture](15-architecture.md).
2. A test that the models of the code match the migrations, column by column.
3. A test that no template holds an inline script or an inline event handler.
4. A test that every route declares a right, except health and sign-in.
5. A test that every value set of the code equals its CHECK constraint.
6. A test that a fixture library, in `tests/fixtures/books/<commit>/`, parses and passes the checker, and that each rule of the checker refuses a broken copy of it.

**QA-011** The integration tests MUST include a test that the application role cannot delete from any table and cannot update a written-once table.

## 3. Mutation checks **[Built]**

**QA-020** For each rule a slice adds, the agent undoes the rule in the code, one rule at a time, runs the tests, and confirms that one test at least fails. Then it restores the rule. A rule whose undoing breaks no test gets a test.

**QA-021** The agent keeps a small script for this in the decision record, which applies each mutation, runs the tests and restores the file. The slice report gives the count, such as "41 of 41 mutations caught".

**QA-022** A fix of a review finding comes with a regression test that fails on the code before the fix. The answer to the review names the test.

## 4. Browser checks **[Built]**

**QA-030** Each slice with pages has a browser check script, such as a Playwright script, kept in the decision record. It drives the pages of the slice for each role it touches, at 1,360 and 390 pixels, and checks:

1. The journey works end to end.
2. At 390 pixels no page scrolls sideways.
3. Each control works by keyboard.
4. A refusal shows its sentence.

**QA-031** A browser on a headless box runs without a display variable, so it never waits for a screen.

**QA-032** A small server on the test database serves the pages with fakes of the outside, so the check needs no lab installation. A fake clock serves time rules, such as the 90 seconds of a tab.

## 5. Reviews **[Built]**

**QA-040** Each pull request gets a review by a second party: a person, or an independent agent given the code and not the author's conclusions. The reviewer reports findings by priority, from P0 to P3.

**QA-041** The author answers each finding in its thread: a fix with its test, or a reason. A P1 or P2 finding blocks the merge until it is fixed or the owner waives it.

**QA-042** The review reads the diff against seven points:

1. Correctness against the requirement it cites.
2. Every write in a transaction with its audit row.
3. Grants: no new DELETE, written-once tables kept so.
4. Secrets: none in code, logs, pages, tickets or exports.
5. Concurrency: a lock where two requests can race.
6. Errors: a sentence for the member, the reason in the log.
7. Tests: a test for each rule, and a regression test for each fix.

**QA-043** The reference's reviews found real faults in nearly every pull request. [20-lessons-learned](20-lessons-learned.md) lists them. A reviewer of a new implementation SHOULD read that file first.

## 6. Definition of done for a slice

1. The requirements of the slice are implemented, and the pull request cites their identifiers.
2. Both check commands pass on the development box, with the counts in the pull request.
3. Each new rule survived a mutation check.
4. The browser check passes at both widths.
5. The migrations go down and up again.
6. The review findings are answered.
7. The decision record holds the slice's section: what was built, the checks and their counts, what is not built, and the open items.
8. The owner named the merge.
