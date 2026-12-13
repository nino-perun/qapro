# 03. The test library format

This file says how tests are written. The books are markdown files in a git repository. People review them like code, and a checker script applies the rules of the import before a merge. The portal imports what this file describes and nothing else.

The [examples/library](examples/library) folder holds a complete small library in this format.

## 1. The library folder **[Built]**

**FMT-001** The library MUST live in one folder of a git repository, the library folder. Its layout is:

```
<library folder>/
  test-objects.md            the Test Object List and the priorities
  shared-procedures.md       the shared procedures
  test-data.md               the test accounts and the feature flags
  <collection>/              one folder for each collection, such as web/ or admin/
    ...any sub-folders.../
      TB-01-sign-in.md       one book
      TB-02-billing.md
  <collection>/
    ...
```

**FMT-002** The three catalogue files MUST sit at the root of the library folder, with exactly these names. The target profile MAY rename them. The import then reads the names from the profile.

**FMT-003** A book MUST be a file whose name starts with its book key and a dash, and ends in `.md`, such as `TB-37-drafts-in-the-planner.md`. The name matches `^<book key>-[A-Za-z0-9._-]+\.md$`.

**FMT-004** The collection of a book is the first folder below the library folder. The target profile lists the collections, each with a key and a label. A book outside a listed collection MUST be refused.

**FMT-005** Files that are neither catalogue files nor books MUST be ignored by the import, such as a README or a picture.

## 2. Identifiers **[Built]**

The defaults below served the reference. The target profile MAY replace each pattern. The checker and the import read the patterns from one place.

| Identifier | Default pattern | Example | Rule |
|---|---|---|---|
| Book key | `TB-\d+` | `TB-37` | Unique in the library. |
| Case key | `TC-\d+-\d+[a-z]?` | `TC-37-04`, `TC-12-03b` | Unique in the library. Never changes, also when the case moves to another book. The first number is the book of its birth and need not match its home book later. |
| Test object key | `TO-\d\d` | `TO-07` | Unique in the Test Object List. |
| Shared procedure key | `SP-\d\d` | `SP-02` | Unique in the procedures file. |
| Test account name | `[A-Z][A-Z0-9-]*` | `ACC-OWNER`, `PB-LIVE` | Unique across accounts and flags. Written in backticks in the catalogue. |
| Feature flag name | `[A-Za-z0-9_-]+` | `trial_wall_v1` | Unique across accounts and flags. The name is the key that the target application uses. |
| Placeholder | `\{[A-Za-z][A-Za-z0-9_.-]*\}` | `{draft_b1}`, `{ACC-OWNER.email}` | See section 6. |

**FMT-010** An identifier MUST be a name and not a place. The portal finds a case by its key, never by its book or its position.

**FMT-011** A key that was used MUST NOT be reused for another case, even after the first case is withdrawn. The checker cannot see history, so this is a rule for authors and reviewers.

## 3. A book **[Built]**

A book has a title, an opening text, optional sections that hold no case, and its cases.

```markdown
# TB-37 Who sees a draft in the planner, and what may change it

This book is for the tester who checks ... (the opening text)

Read the file [TB-20-conventions.md](TB-20-conventions.md) first.

## Terms of this book

...

## TC-37-01 An ordinary member sees the member's own drafts

...the parts of the case...

---

## TC-37-02 The owner and a manager see every draft

...
```

**FMT-020** The first heading of level 1 MUST start with the book key, then the title: `# TB-37 <title>`. The key in the heading MUST equal the key in the file name.

**FMT-021** Every heading of level 2 that matches `## <case key> <title>` starts a case. The case runs to the next heading of level 2 of any kind.

**FMT-022** A heading inside a fenced block of code, opened by three backticks or three tildes, MUST NOT count as a heading.

**FMT-023** Everything outside the cases is the body of the book. The import keeps it as markdown, and the book page shows it. A rule `---` left at the end of the body is dropped.

**FMT-024** A book without a case MUST have a title that starts with the word of the profile for conventions books, by default "Conventions", such as `# TB-00 Conventions of the web books`. Any other book without a case MUST be refused.

**FMT-025** Lines MAY be wrapped. A part that starts on a line with a bold marker runs on until a blank line, another bold marker, a heading, a rule, a table or a numbered item.

## 4. A test case **[Built]**

A case holds these parts. Each part starts with a bold marker at the start of a line. Their order in the file does not matter, but authors SHOULD keep the order below.

```markdown
## TC-37-04 The editors refuse a colleague's draft in plain words, negative

This is on development and not yet in production.

**Verifies** rule 44 on the editor pages. A colleague's unpublished draft opens in no editor.

**Test objects.** TO-08, TO-10, TO-23

**Priority.** High

**Uses.** ACC-OWNER, ACC-MEMBER, ACC-COLLEAGUE, draft_guardrails_v1

**Depends on** TC-37-01

**Preconditions.**

1. The draft B1 and the post B2 of `ACC-COLLEAGUE` exist.
2. The tester is signed in as `ACC-MEMBER`.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `draft_b1` | object | The unpublished draft of `ACC-COLLEAGUE`. Make it in the planner. |
| `post_b2` | object | A published post of `ACC-COLLEAGUE`. |
| `refusal` | literal | `This draft is not available to you.` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open the page `/{ACC-OWNER}/editor/{draft_b1}`. | The page shows the sentence {refusal}, with the test identifier `editor-draft-refused`. |
| 2 | Open the page `/{ACC-OWNER}/editor/{post_b2}`. | The editor area with the test identifier `editor-canvas` is shown. |

**Postconditions.**

1. Nothing has changed.

**Source evidence.** The pages `pages/editor/[id].vue` and the function `readEditorDraft` of `helpers/editorDraft.js`.
```

### 4.1 The parts

| Part | Marker | Required | Form | Meaning |
|---|---|---|---|---|
| Title | `## <key> <title>` | Yes | One line | A plain statement of what the case proves. The word "negative" at the end marks a case that checks a refusal. |
| Notes | Any paragraph without a marker | No | Paragraphs | Context, such as "This is on development and not yet in production". The case page shows them above the parts. |
| Verifies | `**Verifies**` | Yes | Prose | The rule, ticket or requirement that the case proves. |
| Test objects | `**Test objects.**` | Yes, once | Comma list of test object keys | The domains the case touches. |
| Priority | `**Priority.**` | Yes, once | One of the priorities | How much harm a failure would do. The section Priorities of [test-objects.md](examples/library/test-objects.md) defines them. |
| Uses | `**Uses.**` | Yes, once | Comma list, or `None.` | The test accounts, shared procedures and feature flags the case uses. |
| Depends on | `**Depends on**` | No | Case keys, joined by commas, "and" or "or" | The cases that must pass before this one. "TC-03-02 or TC-03-03" needs either of them. |
| Leads into | `**Leads into**` | No | Case keys | The cases that run after this one. Each of them depends on this case. |
| Preconditions | `**Preconditions.**` | Yes | Numbered list, or `None.` | What must hold before step 1. Prepare shows each item as a checkbox. |
| Test data | `**Test data.**` | When a step holds a placeholder that is not a test account | Table, or `None.` | The values of this case. Section 6 describes them. |
| Steps | `**Steps.**` | Yes | Table with the columns `#`, `Action` and `Expected result` | The steps, numbered from 1. |
| Postconditions | `**Postconditions.**` | Yes | Numbered list, or `None.` | What must hold again after the test, such as removed rows. Clean up shows each item as a checkbox. |
| Source evidence | `**Source evidence.**` | No | Prose | Where in the code the behaviour lives. The portal shows it folded on the case page and never reads the code. |

**FMT-030** The parser MUST record every occurrence of each part, and the checker decides. A part that appears twice is a fault, not a silent overwrite.

**FMT-031** A precondition or postcondition MAY start on the marker line, as in `**Postconditions.** Nothing has changed.` That text is the first item.

**FMT-032** A list item that starts with `> ` is its own item. A paragraph without a number continues the item before it.

### 4.2 The steps table

**FMT-040** The steps table MUST have a header row and a rule row. Each later row is a step when its first cell is a whole number.

**FMT-041** A pipe inside a cell MUST be written `\|`. The parser splits cells only on a pipe that no backslash escapes, and turns `\|` back into `|`.

**FMT-042** The inline markdown of a cell MUST be kept. Bold marks the visible text of a control, such as **Approve**. Backticks mark a literal value, such as a test identifier or a sentence to compare. The pages render both, and a literal value gets a copy button.

**FMT-043** A parenthesis that cites a source file and a line, such as `(pages/index.vue:12-14)`, MUST be taken out of the cell and kept beside the step as its source. A parenthesis that only holds a backticked line number, such as ``(`:311`)``, counts as a citation too. Any other parenthesis stays in the text. The profile lists the file extensions that count, by default `vue`, `js`, `ts`, `md`, `py`, `php` and `sql`.

**FMT-044** Each step MUST have an expected result. A step that only prepares something still says what the tester sees.

**FMT-045** A step SHOULD hold one action. A long sequence of actions belongs in several steps or in a shared procedure.

### 4.3 The line Uses

**FMT-050** Each item of Uses MUST be the name of a test account, a shared procedure or a feature flag in the catalogue files. Backticks around an item are allowed and ignored.

**FMT-051** A feature flag in Uses is needed on. The word `off` after its name says the case needs it off, as in `member_export_v1 off`. The word `off` MUST follow only a flag.

**FMT-052** A name MUST appear once in Uses. A case starts with one state of each flag.

**FMT-053** `None.` alone means the case uses nothing. `None off` is a fault.

**FMT-054** A case MUST name in Uses every shared procedure that its steps or conditions tell the tester to run. The portal derives the needs of a case from the procedures of its Uses, as section 7 says.

**FMT-055** The state of a flag MUST be written in Uses and MUST NOT be written as a precondition. **[New]** The reference let authors write flag states in preconditions as well, and had to guess which precondition was about a flag. The checker SHOULD warn when a precondition names a flag of the catalogue.

### 4.4 The test objects and the priority

**FMT-060** Each test object of a case MUST exist in the Test Object List.

**FMT-061** A case MUST name one test object at least that is not cross-cutting.

**FMT-062** The priority MUST be one of the priorities of the profile, by default `Critical`, `High`, `Normal` and `Low`. A trailing full stop is allowed.

**FMT-063** A case takes the priority of its most severe check. A case that would expose one tenant's data to another is Critical, even if most of its steps are cosmetic.

## 5. The catalogue files **[Built]**, with explicit columns **[New]**

The reference read some columns by position and some meanings from the opening words of a sentence. This specification reads every table by its header row, so a new column never breaks an old one.

**FMT-070** The parser MUST read a catalogue table by the names in its header row. A missing optional column reads as empty. A missing required column refuses the whole copy with a sentence that names the file and the column.

### 5.1 test-objects.md

The file holds the Test Object List and the definitions of the priorities.

```markdown
## The Test Object List

| ID | Name | Kind | Scope | Default subsystem | Main books |
|---|---|---|---|---|---|
| TO-01 | Sign-in and registration | domain | Signing in with a password or a code, registering, resetting a password. | Platform API | TB-01, TB-26 |
| TO-23 | API access control | cross-cutting | The refusals of the API: a missing sign-in, another tenant's data, a crafted request. | Platform API | TB-12 |
```

| Column | Required | Meaning |
|---|---|---|
| ID | Yes | The test object key. |
| Name | Yes | A short name. |
| Kind | Yes **[New]** | `domain` or `cross-cutting`. The reference hard-coded three cross-cutting keys. |
| Scope | Yes | What belongs to the test object, in two or three sentences. |
| Default subsystem | Yes | A value of the field Subsystem of the QA project. A ticket from a case proposes the subsystem of the first test object of the case. |
| Main books | No | The books that hold most of its cases. Shown on the page, not checked. |

The section on priorities holds a table with one row for each priority and a sentence of what a failure at that priority would do. The portal shows it on the page of the Test Object List. The priorities and their order come from the profile, not from this table.

### 5.2 shared-procedures.md

Each procedure is a section of level 2.

~~~markdown
## SP-02 Turn a flag on or off for one tenant

**Needs.** database. A person signed in to the target signs in again before the change shows.

**Steps.**

1. When the tenant holds no row for the flag, write one.

   ```sql
   INSERT INTO tenant_flag (tenant_id, flag_id, enabled)
   SELECT {tenant}, id, 1 FROM flag WHERE flag_key = '{flag}';
   ```

2. When it holds a row, update the column `enabled` of that row instead.

**Undo.** Remove the row that step 1 wrote, or set the column back.

**Source.** Moved here from section 2.4 of TB-20 on 17 November 2026.
~~~

| Part | Required | Meaning |
|---|---|---|
| Heading | Yes | `## <procedure key> <title>`. |
| Needs | Yes | The first sentence lists capability keys of the profile, separated by commas or "and", such as `browser, database`. **[New]** Later sentences are prose and do not count. |
| Steps | Yes | Markdown: a numbered list, with blocks of code where needed. Kept as markdown and shown inline. |
| Undo | Yes | What the postconditions of a case must do to remove what the procedure made. "Nothing." is a value. |
| Source | No | Where the steps were written before. |

**FMT-080** The first sentence of Needs MUST hold only capability keys of the profile. An unknown word refuses the copy. **[New]** The reference read the first sentence as prose and ignored alternatives after ", or". Explicit keys remove that guess.

**FMT-081** A procedure is versioned like a case. A change of its text makes a new procedure version.

**FMT-082** **[New]** A placeholder inside a procedure, such as `{tenant}` or `{flag}`, names a value that the tester takes from the case that runs it. The portal shows it as a marked gap and does not fill it, because one procedure serves many cases. The checker does not check it.

### 5.3 test-data.md

The file holds one table of test accounts for each collection, and one table of feature flags.

```markdown
## Test accounts: web

| Name | Kind | Role | Belongs to | Purpose | Lab | Development | User acceptance | How it is made | Who makes it |
|---|---|---|---|---|---|---|---|---|---|
| `ACC-OWNER` | tenant | | | The owner of a complete tenant. | Tenant 2353 | Not set | Not set | Register a tenant and complete its setup. | The tester. |
| `ACC-MEMBER` | user | member | `ACC-OWNER` | An ordinary member of the tenant of `ACC-OWNER`. | Not set | Not set | Not set | The owner invites an address. It joins with SP-12. | The tester. |
| `ACC-STAFF` | staff | | | A staff identity of the admin console. | Not set | Your own staff account | Your own staff account | A staff user of the environment. | The administrator of the environment. |
| `ACC-NEW` | new | | | Registration. A new address for each run. | New for each run | New for each run | New for each run | A new alias of a mailbox that the tester reads. | The case. |

## Feature flags

| Name | Scope | What it guards |
|---|---|---|
| `trial_wall_v1` | tenant | The wall after a trial ends. |
| `member_export_v1` | platform | The export of a member's own material. |
```

The heading of an accounts table is `## Test accounts: <collection key>`. The heading of the flags table is `## Feature flags`. The profile MAY change both headings.

| Column of an accounts table | Required | Meaning |
|---|---|---|
| Name | Yes | The account name, in backticks. |
| Kind | Yes **[New]** | `tenant`, `user`, `staff` or `new`. A tenant and a user are searched in the target. A staff identity takes a label. A new identity is made by the case itself. |
| Role | For a user | A role key of the target profile, such as `owner`, `manager` or `member`. Empty means any role. |
| Belongs to | For a user | The tenant account whose tenant the user belongs to, in backticks. Empty means any tenant. |
| Purpose | Yes | What the account is for, in one or two sentences. |
| One column for each environment | Yes | The label of the environment from the profile, such as `Development`. The value is a reference, `Not set`, `New for each run`, or a short label. |
| How it is made | Yes | How the account comes to exist on an environment, naming the shared procedures it needs. |
| Who makes it | Yes | A role of the people: the tester, staff, the test lead, the administrator of the environment, or the case. |

| Column of the flags table | Required | Meaning |
|---|---|---|
| Name | Yes | The flag key, in backticks. |
| Scope | Yes **[New]** | `tenant` or `platform`. A platform flag holds for every tenant, and its tenant state is never read. |
| What it guards | Yes | The behaviour behind the flag. |

**FMT-090** A value of an environment column MUST be one of these forms:

| Form | Meaning |
|---|---|
| `Tenant <id>` | The tenant with that identifier in the target. |
| `User <id>` | The user with that identifier. |
| `Not set` | No shared value on this environment. A case that needs it blocks until a tester or a preparer gives one. |
| `New for each run` | The case makes it. The value is never kept in advance. |
| Any other short text | A label, such as "Your own staff account". Only for the kind `staff`. |

**FMT-091** The catalogue MUST hold no password, no token, no key and no address of a mailbox.

**FMT-092** A name MUST appear once across all accounts and flags. A key named twice refuses the whole copy with a sentence.

## 6. Placeholders and the values of a case **[Designed]**, enforced from the start **[New]**

The reference designed placeholders but deferred their enforcement, because its old books used many marks. A new library starts clean, so the import enforces them from day one.

**FMT-100** A step, a precondition or a postcondition writes every value that the portal fills as a placeholder in braces, such as `{draft_b1}`.

**FMT-101** A placeholder MUST name one of these sources:

| Placeholder | Source |
|---|---|
| `{ACC-OWNER}` | The identifier of the test account `ACC-OWNER`, which the case names in Uses. |
| `{ACC-OWNER.name}`, `{ACC-OWNER.email}`, `{ACC-OWNER.tenant}` | An attribute of that account, as the target adapter returns it. `tenant` is the tenant identifier of a user. |
| `{draft_b1}` | A row of the table Test data of the case. |

**FMT-102** The import MUST refuse a book in which a placeholder names no source. The fault names the case, the part and the placeholder.

**FMT-103** The table Test data of a case has three columns: `Name`, `Kind` and `Value or explanation`. The kinds are:

| Kind | Who fills it | What the portal does |
|---|---|---|
| `literal` | Nobody. The book holds the value. | Shows the value with a copy button. |
| `object: <object kind>`, such as `object: draft` | The tester, in Prepare, with a search of the target for objects of that kind. | Shows what the object is and how to make it. The tester types words of the object and picks a row. On an environment the portal cannot reach, the tester types the identifier, and the explanation gives the query that finds it. |
| `new` | The tester, in Prepare. | A new mail address or name for this test. The portal warns when the same value was used before on that environment. |
| `produced` | The tester, at a step. | The column holds `Step <n>.` and an explanation. The portal shows a field at that step and fills the value into the later steps. |

**FMT-106** **[New]** The object kind after `object:` MUST be an object kind of the profile. The checker refuses an unknown kind. The reference mapped each row to a kind by its name, which a new implementation does not repeat.

**FMT-104** A case MUST NOT list a password, a token or a one-time code as a value. A step that needs one says where the tester reads it, and the portal shows no field for it.

**FMT-105** A two-column table, `Field` and `Value`, MAY be accepted for old books. Each row then counts as `literal`. A profile that accepts it says so.

## 7. What a case needs **[Built]**, with explicit keys **[New]**

**FMT-110** The needs of a case are the union of the capabilities of the shared procedures in its Uses, plus `browser`. The case page and Prepare list them.

**FMT-111** The profile marks some capabilities as privileged, such as `database` and `server`. A case that needs a privileged capability goes to internal members only, as [06-test-runs](06-test-runs.md) says.

**FMT-112** A capability that external testers may also hold, such as a staff session of an admin console, MUST NOT be privileged. The reference first restricted staff sessions, then found that external testers also held them.

## 8. The checker script **[Built]**

**FMT-120** The library repository MUST hold a checker script that applies the rules of this file and of section 3 of [04-import](04-import.md). A book that passes the checker passes the import.

**FMT-121** The checker and the import MUST share one definition of the rules. Either the import calls the checker's module, or both follow one rule list with tests that feed both the same fixtures.

**FMT-122** The checker exits with a non-zero code on any fault and prints one sentence for each fault, naming the book, the case and, where it helps, the step.

**FMT-123** A build of the library repository SHOULD run the checker on every pull request that changes the library folder.

The full list of rules is:

| No. | Rule | Scope |
|---|---|---|
| 1 | The three catalogue files exist and parse. Each names a key once. | Copy |
| 2 | Every required column of each catalogue table exists. | Copy |
| 3 | The book key in the first heading equals the key in the file name. | Book |
| 4 | Two files do not share a book key. | Copy |
| 5 | A book without a case is a conventions book. | Book |
| 6 | A case key is unique across the copy, and once within its book. | Copy |
| 7 | The line Verifies exists. | Case |
| 8 | The lines Test objects, Priority and Uses each exist once, and none is empty. | Case |
| 9 | Every test object exists, and one at least is not cross-cutting. | Case |
| 10 | The priority is one of the profile. | Case |
| 11 | Every item of Uses is an account, a procedure or a flag. `off` follows only a flag. No item twice. | Case |
| 12 | The steps are numbered from 1 without a gap, and each has an expected result. | Case |
| 13 | Every placeholder has a source. Every `object:` row names an object kind of the profile. **[New]** | Case |
| 14 | Every key in Depends on and Leads into is a case of the copy. A missing key is a warning, not a fault. | Case |
| 15 | The first sentence of Needs of each procedure holds only capability keys. **[New]** | Copy |
| 16 | A precondition that names a flag is a warning. **[New]** | Case |
| 17 | The collection of each book is listed in the profile. | Book |

## 9. Writing guidance for test authors

1. Write each step as one action and its expected result, in plain sentences.
2. Name controls by their visible text in bold, and test identifiers in backticks.
3. Write a negative case for each refusal that matters, and end its title with "negative".
4. Put each repeated block of three steps or more into a shared procedure.
5. Give each test account one purpose. Reuse an account only where the catalogue says it can serve.
6. Write a postcondition for every row, account or flag change the test makes, so Clean up can undo it.
7. Never write a value that changes between environments into a step. Use a placeholder.
8. A case that needs another case to pass first names it in Depends on. The order of work then follows it.
