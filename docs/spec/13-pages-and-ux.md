# 13. Pages and the experience of using them

The portal is a set of server-rendered pages with one small page script. Every page of a tester says what to do next. The words are plain.

## 1. Mockups first **[Built]**

**UX-001** Before the coding of phase 1, the agent MUST build static HTML mockups of the main pages and the owner MUST check them. The reference built 24 screens, then 29, in the look of the company's internal tools, as one file that opens without a server. The owner's remarks changed the workflow, the wording and two pages before any code existed.

**UX-002** The mockups use real cases of the library, word for word, and invented people. Each screen names the member it shows and the phase that builds it.

**UX-003** The mockups stay in the decision record of the portal. A later change of a main page updates its mockup first.

## 2. Wording **[Built]**

**UX-010** Every text is a direct statement in plain words: "Start step 1", "This case waits for TC-40-01".

**UX-011** No abbreviation on a page, except the keys P, F, B and N on the four buttons of a step. Write "version", "minutes" and the names of the environments in full.

**UX-012** No reasons and no references to decisions on a page. The guide page MAY explain.

**UX-013** A refusal says what to change, in one sentence: "Give the test run a name." "A step holds at most 20 files."

**UX-014** Times show in UTC, and say so. Dates show as "3 December 2026".

**UX-015** The pages never use the word "armed". A thing is ready.

## 3. Always knowing the next step **[Built]**

**UX-020** My work opens with a dark card that names one thing to do, such as "Continue case TC-37-04 at step 4", with one button.

**UX-021** The page of a test run opens with the same card for the test lead, naming the first thing that needs them, such as a blocked case, a sent step waiting for days, or an account without a preparer.

**UX-022** Each screen of a test shows the four parts with the current one marked, and a line Now. The line is blue, and red after a failed step.

**UX-023** After the close of a case, the next case waits on a dark card with the button Start.

**UX-024** My test data names the first account without a value.

**UX-025** A page How it works explains the portal in plain steps, for each role. It opens from the top bar and from My work. It says how to ask for a new member.

## 4. The top bar **[Built]**

The top bar holds, for each member only the items their role opens:

| Item | Opens for | Page |
|---|---|---|
| My work | Members who execute | `/my-work`, with a counter |
| Library | Everyone | `/library` |
| Test runs | Everyone | `/test-runs` |
| Releases | Members who read every run | `/release-readiness` |
| Reports | Everyone with a report | `/reports`, the first report the member may open |
| Members and audit | Administrators and test leads | `/members` |
| How it works | Everyone | `/guide` |

**UX-030** The counter of My work counts the cases to start or continue, the sent steps waiting, the retests waiting and the accounts to prepare. Free cases do not count.

**UX-031** The member's name and Sign out sit at the right.

## 5. The pages **[Built]** unless marked

| Page | Address | For | Section |
|---|---|---|---|
| Start | `/` | Everyone | Redirects to My work, or to the library for a viewer. |
| How it works | `/guide` | Everyone | Section 3. |
| My work | `/my-work` | Members who execute | Section 6. |
| Library and its tabs | `/library/...` | Everyone | [04-import](04-import.md), section 6. |
| Import | `/library/import` | Test leads | [04-import](04-import.md). |
| Environment data | `/library/environment-data` | Everyone | [09-test-data](09-test-data.md), section 6. |
| Test runs | `/test-runs` | Everyone, filtered | [06-test-runs](06-test-runs.md), section 11. |
| New run, part 1 to 4 | `/test-runs/new`, `/test-runs/{id}/describe`, `/cases`, `/test-data`, `/assign` | Test leads | [06-test-runs](06-test-runs.md). |
| A test run | `/test-runs/{id}` | Readers of the run | [06-test-runs](06-test-runs.md), section 10. |
| My test data | `/test-runs/{id}/my-data` | The testers of the run, and test leads | [09-test-data](09-test-data.md), section 3. |
| A test | `/tests/{id}/...` | The tester, and readers read-only | [07-execution](07-execution.md). |
| Steps sent to me | `/sent-steps/{id}` | The receiver | [07-execution](07-execution.md), section 5. |
| Release readiness | `/release-readiness` | Readers of every run | [14-reporting-and-exports](14-reporting-and-exports.md). |
| Reports | `/reports/defects`, `/reports/environment`, `/reports/effort`, `/reports/coverage` **[Designed]** | By report | [14-reporting-and-exports](14-reporting-and-exports.md). |
| Members and audit | `/members`, `/members/audit` | Administrators, test leads for the list | [12-identity-and-access](12-identity-and-access.md). |
| Not allowed | any | - | A page inside the top bar, so the member keeps the navigation. |

## 6. My work **[Built]**

My work has these parts, in order:

1. The dark card of the next step.
2. My cases: the member's cases of running runs in the order of work, each with its run, priority, state and a button Start or Continue. A case that waits for another says so.
3. Steps sent to me: each with its sender, its case, its age and a button Open.
4. Retests that wait. **[Designed]**
5. Accounts to prepare: each with its run, its account, the note and the button It is prepared.
6. Runs where a value of mine is missing: each with a link to My test data.
7. Free cases: the cases without a tester in running runs that the member may take, each with Take this case.

**UX-040** A tester with no case left sees the free cases first under the card.

## 7. Layout **[Built]**

**UX-050** The pages are checked at two widths: 1,360 pixels and 390 pixels. At 390 pixels no page scrolls sideways. A wide table scrolls inside its own box.

**UX-051** The look copies the company's internal tools: their colours, type, top bar, cards, tables and pills, from their style sheet. The profile names the source. The portal shares no code with those tools.

**UX-052** The CSS framework and the fonts are kept in the repository. No page loads anything from a CDN or another site.

**UX-053** Every control works by keyboard. A button that shows more rows shows and hides them by mouse and by keyboard.

**UX-054** A long word in typed text, such as an address or a line of a console, breaks where it must, so no text runs off its box.

## 8. The page script **[Built]**

**UX-060** One small script serves every page: the keys of a step, the paste of a screenshot, the drop of a file, the upload progress, the saves of the fields, the tab heartbeat, the keep-alive ping, the toasts and the confirmation dialogs.

**UX-061** No template holds an inline script or an inline event handler, such as `onchange`. The content security policy refuses them. A unit test MUST scan every template for `<script>` without `src` and for `on*=` attributes. The reference found three filters that ran their form by an inline handler, which the policy of the box broke.

**UX-062** A refusal of a fetch arrives as JSON with a sentence in `detail`, which the script shows in a toast. A refusal of a page navigation arrives as an HTML page inside the top bar.

## 9. Notifications **[Designed]**

**UX-070** Each member has the list My work with its counters. It is the main channel.

**UX-071** The portal also sends a chat message, such as Slack, for each new case assigned, steps sent, steps back, retest waiting and account to prepare. Each member has a switch for the messages. A member who is not in the chat workspace sees My work only.

**UX-072** The portal posts no digest to a channel.

**UX-073** The chat application and its token are provided by the owner and kept as secret settings.
