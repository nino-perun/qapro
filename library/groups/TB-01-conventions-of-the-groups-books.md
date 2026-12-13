# TB-01 Conventions of the groups books

This book holds no test case. It says how the groups books of TQPro are written and read, for testers, for the test lead and for the agents that run the same cases on the lab. Read it before any other groups book.

Wave 1 covers inbound groups: the pages of the admin portal under **Inbound Groups**. Outbound groups come in wave 2 and follow the same conventions.

## 1. Where the tests run

1. The groups books run on two environments, and never on production:

   | Environment | Address of the main test tenant | Who runs the books there |
   |---|---|---|
   | Lab | `https://tqa-alpha.vanevski.net/` | The automated runners, and developers |
   | AWS testing | `https://tqa-alpha.test.perunapps.com/` | Manual testers |

2. Every case runs in a test tenant whose code starts with `tqa-`. Never run a case in any other tenant, even when it is at hand. The tenants and their users are listed in [test-data.md](../test-data.md).
3. A change is tested on the lab first. When the lab run is satisfactory, the change is deployed to AWS testing and the books are run there by hand. A fix of a fault found on AWS testing is checked again on the lab before it goes back to AWS testing.

## 2. Builds

1. The portal reads the build of the API and of the admin portal from the environment, and records it on every step you save. You never type a build number.
2. When the environment is redeployed in the middle of a case, carry on. The steps saved after the deployment carry the new build, and a step that failed earlier may pass on it.
3. After a deployment of the admin portal, reload each open page while bypassing the browser's cache (**Ctrl+Shift+R**), so that the browser does not keep running older JavaScript. This rule ends when the file names of the admin portal change with each build.

## 3. How to read a case

1. A page is named by its title in the browser tab, with its file in backticks the first time, such as **Incoming Groups** (`groups-list.html`). The pages of inbound groups are:

   | Title | File | Opened from |
   |---|---|---|
   | Incoming Groups | `groups-list.html` | **Inbound Groups** under **Groups** in the side menu |
   | Group Summary | `groups-summary.html` | A group's card on **Incoming Groups** |
   | Group Passengers | `groups-passengers.html` | **Group Summary** |
   | Group Accommodation | `groups-accommodation.html` | **Group Summary** |
   | Rooming List | `groups-rooming.html` | A hotel booking on **Group Accommodation** |
   | Group Activities | `groups-activities.html` | **Group Summary** |
   | Group Transportation | `groups-transport.html` | **Group Summary** |
   | Quotation | `quote.html` | **Quote**, then **Itemized prices** or **Description only**, on **Group Summary**. **PDF Quotation** in the same menu downloads a file instead. |

2. A control is named by its visible text in bold, such as **New Group**. Where the control has an element identifier, the step adds it in backticks the first time, such as **New Group** (`#btnCreateGroup`), so that an agent can find it when the text is only an icon or appears twice.
3. A value in braces, such as `{GRP-AGENT}` or `{group_name}`, is filled in by the portal from the test data of the run. A value in backticks without braces, such as `TQA Hotel Marina`, is typed exactly as written.
4. A case whose title ends in "negative" checks that something is refused.
5. An expected result names what you see on the page. Where the page shows a notice, the case quotes its words. Notices close by themselves after about five seconds, so read or capture them at once.

## 4. People and accounts

1. Each person of a case works in a private browser window of their own, signed in with SP-02. Never use two accounts in one window.
2. Each test user holds exactly one role, so that a case proves what that role may do:

   | Account | Role | What it may do in groups |
   |---|---|---|
   | `GRP-AGENT`, `GRP-AGENT-2` | agent | Everything. Any agent may edit any group of the tenant, also one that another agent made. |
   | `GRP-MANAGER` | manager | Everything an agent may do. |
   | `ALPHA-ADMIN` | admin | Everything an agent may do, and the tenant's master data and users. |
   | `GRP-FINANCE` | finance | Nothing yet. Finance gets endpoints of its own later. |
   | `GRP-GUEST` | guest | Nothing. |
   | `BETA-AGENT` | agent, in the other tenant `TQA-BETA` | Nothing in `TQA-ALPHA`. |

3. No password passes between people. A tester who needs a user creates one with SP-03 and sets the password from the mail.

## 5. Test data

1. **Master data.** The cases use the partner agencies, the transport supplier, the activities and the hotels that SP-04 makes, by their names, such as `TQA Partner Alpha Tours`. Never rename them and never add others whose names start with `TQA`, because a lookup would then offer more than the case expects.
2. **Groups made by a case.** A group that a case makes is named `QA <case key> <date of the run>`, such as `QA TC-10-03 2026-12-07`. The case gives it as a value of the kind `new`.
3. **Dates.** Unless a case says otherwise, a group arrives 14 days after the day of the run and stays four nights. This keeps its events inside the default range of the schedule (30 days).
4. **Currency.** Unless a case says otherwise, a group and everything in it is in AED.
5. **People.** Passengers are invented. Use names such as `Passenger 1` or `Ann Importone`, dates of birth that give the age a case needs, and passport numbers of the form `TQA000001`. Never enter the details of a real person, because the automated runners send what they see to the model providers.
6. **Groups are never deleted.** TQPro has no delete for a group. Clean up sets the status of each group the case made to CANCELLED. To hide old groups on **Incoming Groups**, filter by status.

## 6. Global preconditions

These hold for every case of the groups books and are not repeated in each case.

1. The test tenants `TQA-ALPHA` and `TQA-BETA` exist on the environment, with the master data of SP-04.
2. The accounts that the case names in its line **Uses** exist and can sign in.
3. The browser is a current Chrome, Edge or Firefox on a screen of 1366 by 768 or larger, unless the case checks a smaller screen.
4. Pop-ups and downloads from the tenant's address are allowed, so that the print, PDF and Excel steps work.

## 7. Evidence

1. Capture the whole browser window, with the address bar, for every failed step, and for every step whose expected result names a notice.
2. For a download, attach the file itself: the Excel file, or the PDF of the quotation.
3. When a step fails with an error notice or with nothing happening, open the developer tools of the browser at the tab **Network**, repeat the action, and capture the request that failed with its answer. When you hold a shell on the API host, add its log with SP-08.
4. Remove from any evidence a token, a password, a one-time code, and the session header of a request.

## 8. Raising a ticket

1. A failed step raises a ticket in the QA project from the portal. Write what you saw, not what you think the cause is.
2. The ticket proposes the subsystem of the case's first test object. Change it when the evidence points elsewhere:

   | What the evidence shows | Subsystem |
   |---|---|
   | The page shows or sends something wrong, while the request succeeded | `web-adm` |
   | The request is refused, or answers with an error code | `tqpro-api` |
   | The API log shows an error inside the business logic, such as in `GroupManagerFacade` | `tqpro-app` |
   | A lookup of partners, suppliers or activities returns wrong or missing data | `tq-odoo` |

## 9. Writing a groups case

These rules add to section 9 of the format specification.

1. Start each case from a group that the case makes itself with SP-05, unless it reads only. A case never relies on a group that another case left behind, except through **Depends on**.
2. Write a negative case for each refusal of a role in section 4, and for each refusal of the other tenant.
3. Cite the requirement in **Verifies** by its key in `doc/features/groups/requirements.md`, such as REQ-PAX-002. Where TQPro differs from the requirement by the owner's decision, say so in a note, as for REQ-NFR-004, whose roles are replaced by section 4 of this book.
4. Cite the page module in **Source evidence**, such as `tqweb-adm/js/modules/groups-passengers.js`, and the endpoint where the step depends on one, such as `groups/pax/write`.
5. Leave the calendar page (`groups-calendar.html`) and the legacy pages `groupman.html` and `groupman2.html` out. The calendar is postponed, and the summary page's **Calendar** button that still opens it is not tested.
