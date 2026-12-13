# 05. The data model

This file lists every table, its columns, its constraints and what the application may do with it. The types are PostgreSQL types. Another database MUST offer the same guarantees, as section 1 says.

## 1. Rules for every table **[Built]**

**DM-001** Every table lives in a schema of its own, such as `qa`, never in `public`. A schema of its own means the application role holds only what the migrations grant, table by table. A new table without a grant fails closed: the application cannot read it, and the gap shows at once.

**DM-002** Two database roles exist. The owner role owns every table and runs the migrations. The application role runs the portal. The application role MUST NOT own a table, because an owner can grant itself anything.

**DM-003** The application role MUST hold no DELETE on any table. Each migration revokes everything on its new tables and grants exactly one of these sets:

| Set | Grants | For |
|---|---|---|
| Written once | SELECT, INSERT | History, records and versions. |
| Follows the books | SELECT, INSERT, UPDATE | The current state of library objects. |
| Changed in place | SELECT, INSERT, UPDATE | Working state, such as runs and executions. |
| Read only | SELECT | The table of the migration tool. |

**DM-004** A column that an UPDATE may touch on a written-once table MUST be granted on its own, as `GRANT UPDATE (column) ON TABLE ...`. The reference did this once, for a fact that older versions lacked.

**DM-005** A test of the build MUST check, against a real database, that the application role cannot DELETE from any table and cannot UPDATE a written-once table.

**DM-006** Every identifier column is `bigint GENERATED ALWAYS AS IDENTITY`. Every time is `timestamptz`, written in UTC.

**DM-007** Every value set, such as a status, MUST be a CHECK constraint in the database as well as a constant in the code. A unit test MUST compare the models of the code with the migrations.

**DM-008** Constraint names follow one naming convention, so a migration can drop them by name.

**DM-009** A removed thing keeps its row with the time of the removal, in a column such as `removed_at` or `withdrawn_import_id`. Queries for current state filter on it, and partial indexes cover the current rows.

**DM-010** The schema MUST be at the head of the migrations before the application serves. Section 3 of [15-architecture](15-architecture.md) says how the start-up checks it.

## 2. An overview

```
member ─┬─ web_session
        └─ audit_row

book_import ─┬─ import_book ─ import_fault
             ├─ case_withdrawal
             └─ case_return
book ─ test_case ─ case_version ─┬─ step
                                 ├─ case_data
                                 ├─ case_use
                                 └─ case_membership ─ test_object
shared_procedure ─ procedure_version
test_data_item ─ test_data_value

test_run ─┬─ test_run_build
          ├─ test_run_source ─ test_run_source_case
          ├─ test_run_line ─ execution ─┬─ step_result ─┬─ step_time
          │                             │               ├─ step_change
          │                             │               ├─ evidence
          │                             │               └─ ticket_step ─ ticket ─ ticket_change
          │                             ├─ sent_step
          │                             ├─ execution_value
          │                             └─ execution_flag
          ├─ own_value
          ├─ run_data_start
          ├─ run_data_default
          └─ run_data_preparer

flag_setting, flag_change, flag_read, flag_tenant_state
test_set, test_set_case            [Designed]
notification                       [Designed]
```

## 3. Members, sessions and the audit **[Built]**

### member

A person who signed in at least once.

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| idp_subject | text | No | The subject of the identity provider. Unique. |
| user_name | text | No | The user name at the identity provider. |
| full_name | text | Yes | |
| email | text | Yes | |
| role | text | No | `administrator`, `test_lead`, `tester` or `viewer`. |
| works_for | text | No | `internal` or `external`. |
| state | text | No | `active` or `ended`. Default `active`. |
| first_sign_in_at | timestamptz | No | |
| last_sign_in_at | timestamptz | No | |
| ended_at | timestamptz | Yes | Set when the access ended. |
| ended_by_member_id | bigint → member | Yes | |

Constraints: `(state = 'ended') = (ended_at IS NOT NULL)`. An external member's role is `tester` or `viewer`. Grants: changed in place.

### web_session

The sessions, held on the server.

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | text | No | The SHA-256 of the session identifier, never the identifier. Primary key. |
| member_id | bigint → member | No | |
| idp_subject | text | No | |
| user_name | text | No | |
| roles | text[] | No | The roles of the access token at the last check. |
| groups | text[] | No | The groups of the access token at the last check. |
| csrf_token | text | No | |
| id_token | text | Yes | Kept for the sign-out at the identity provider. |
| refresh_token | text | Yes | The newest refresh token. |
| created_at | timestamptz | No | |
| last_seen_at | timestamptz | No | |
| roles_checked_at | timestamptz | No | |
| expires_at | timestamptz | No | The absolute end. |
| revoked_at | timestamptz | Yes | |
| user_agent | text | Yes | |
| source_ip | inet | Yes | |

Indexes on `member_id` and `expires_at`. Grants: changed in place.

### audit_row

Who changed what and when. Written once.

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| at | timestamptz | No | Default now. |
| actor_member_id | bigint → member | Yes | Null for the system. |
| actor_name | text | No | The name at the time of the action. |
| actor_role | text | Yes | |
| action | text | No | A code, such as `run.started`. The sentence comes from the code, as section 7 of [12-identity-and-access](12-identity-and-access.md) says. |
| subject_member_id | bigint → member | Yes | The member the action is about. |
| detail | jsonb | No | The values the sentence needs. Never a secret. |
| source_ip | inet | Yes | |

Index on `at`. Grants: SELECT, INSERT only. The owner role holds the table, so only the owner could remove a row.

## 4. The library **[Built]**

### book_import

One run of the import. Written once.

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| location | text | No | The location of the copy. |
| copy_name | text | No | The folder name, a commit. |
| commit | text | No | From the manifest. |
| commit_message | text | Yes | |
| committed_at | timestamptz | Yes | |
| copied_at | timestamptz | Yes | |
| member_id | bigint → member | No | Who started it. |
| at | timestamptz | No | |
| outcome | text | No | `done` or `refused`. A copy with some refused books is `done`. |

### import_book

The outcome of each book of an import. Primary key `(import_id, book_key)`. `outcome` is `imported` or `refused`. Written once.

### import_fault

Each reason a book or the copy was refused: `import_id`, `book_key` null for the copy, `case_key` null for a book fault, and `text`. Index on `import_id`. Written once.

### book

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| key | text | No | Unique. |
| title | text | No | |
| collection | text | No | A collection key of the profile. |
| file_name | text | No | |
| body | text | No | The markdown outside the cases. |
| reference | boolean | No | True for a conventions book. |
| position | integer | No | The order of the books. |
| import_id | bigint → book_import | No | The import that last changed it. |
| withdrawn_import_id | bigint → book_import | Yes | |

Grants: follows the books.

### test_case

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| key | text | No | Unique. |
| book_id | bigint → book | No | The home book now. |
| position | integer | No | The place in the book. |
| withdrawn_import_id | bigint → book_import | Yes | |

Index on `book_id`. Grants: follows the books.

### case_withdrawal and case_return

Each is `(import_id, test_case_id)` as primary key. A withdrawal or a return of one case by one import. Written once.

### case_version

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| test_case_id | bigint → test_case | No | |
| number | integer | No | From 1. Unique with the case. |
| import_id | bigint → book_import | No | The import that made it, which names the commit. |
| content_sha256 | text | No | |
| title | text | No | |
| verifies | text | No | |
| priority | text | No | A priority of the profile. |
| preconditions | text[] | No | |
| postconditions | text[] | No | |
| notes | text[] | No | |
| source_evidence | text | No | |
| depends_on | text | No | As written. |
| leads_into | text | No | As written. |
| change | text | No | The change text of section 4 of [04-import](04-import.md). |

Index on `import_id`. Written once.

### step

`case_version_id`, `number`, `action`, `expected`, `source`. Unique `(case_version_id, number)`. Written once.

### case_data

The rows of the table Test data of a version. Primary key `(case_version_id, position)`. Columns `name`, `kind` (`literal`, `object`, `new`, `produced`) **[New]**, `object_kind` for an object row **[New]**, `value`, and `step` for a produced value **[New]**. Written once.

### case_use

The items of Uses of a version. Primary key `(case_version_id, position)`. Columns `name` and `flag_off`. `flag_off` is null for an item that is not a flag, and null also for a flag version imported before the format gave the state. Written once, with UPDATE granted on `flag_off` alone, under the rule IMP-062.

### case_membership

`case_version_id`, `test_object_id`, `position`. Primary key `(case_version_id, test_object_id)`. Index on `test_object_id`. Written once. The membership belongs to the version, so a case that moves between test objects keeps the history.

### test_object

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| key | text | No | Unique. |
| name | text | No | |
| kind | text | No | `domain` or `cross-cutting`. **[New]** |
| scope | text | No | |
| subsystem | text | No | The default subsystem. |
| main_books | text | No | |
| position | integer | No | |
| withdrawn_import_id | bigint → book_import | Yes | |

Grants: follows the books.

### shared_procedure and procedure_version

`shared_procedure` holds `key` (unique), `position` and `withdrawn_import_id`. Grants: follows the books.

`procedure_version` holds `shared_procedure_id`, `number` (unique with the procedure), `import_id`, `content_sha256`, `title`, `needs` as written, `capabilities` as `text[]` **[New]**, `steps` as markdown, `undo` and `source`. Written once.

### test_data_item

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| name | text | No | Unique. |
| kind | text | No | `account` or `flag`. |
| collection | text | Yes | For an account. |
| account_kind | text | Yes | `tenant`, `user`, `staff` or `new`, for an account. **[New]** |
| role | text | Yes | For a user. |
| belongs_to_item_id | bigint → test_data_item | Yes | The tenant account of a user. |
| flag_scope | text | Yes | `tenant` or `platform`, for a flag. **[New]** |
| purpose | text | No | |
| how_made | text | No | Default empty. |
| made_by | text | No | Default empty. |
| position | integer | No | |
| withdrawn_import_id | bigint → book_import | Yes | |

Constraints: `(kind = 'account') = (collection IS NOT NULL)`, and the same for `account_kind`. `(kind = 'flag') = (flag_scope IS NOT NULL)`. Grants: follows the books.

### test_data_value

The default value of an account on one environment. Primary key `(test_data_item_id, environment)`. `value` is text, null for `Not set`. Grants: follows the books.

## 5. Test runs **[Built]**

### test_run

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| name | text | No | 1 to 200 characters. |
| environment | text | No | An environment key of the profile. |
| release | text | Yes | Matches the release pattern of the profile. |
| ticket | text | Yes | Matches the change ticket pattern of the profile. |
| planned_start | date | Yes | |
| evidence_every_step | boolean | No | A file is required on every step, also a passed one. Default false. |
| exit_critical_passed | boolean | No | Default true. |
| exit_high_ran | boolean | No | Default true. |
| exit_no_open_ticket | boolean | No | Default true. |
| exit_no_down_block | boolean | No | Default true. |
| state | text | No | `draft`, `running` or `closed`. Default `draft`. |
| created_by_member_id | bigint → member | No | |
| created_at | timestamptz | No | |
| started_at, started_by_member_id | | Yes | |
| closed_at, closed_by_member_id | | Yes | |

Grants: changed in place.

### test_run_build **[New]**

The reference held two build columns, one for each component of its target. A target with other components lists them in the profile.

| Column | Type | Null | Meaning |
|---|---|---|---|
| test_run_id | bigint → test_run | No | |
| component | text | No | A build component key of the profile, such as `api`. |
| build | text | No | The build number or label, empty when not known yet. |

Primary key `(test_run_id, component)`. Grants: changed in place.

### test_run_source

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| test_run_id | bigint → test_run | No | |
| kind | text | No | `book`, `test_object`, `cases`, `run` or `test_set`. The last two are **[Designed]**. |
| key | text | Yes | The book, test object, run or set. Null for `cases`. |
| cases | text[] | No | The case keys for `cases`. Empty otherwise. |
| priorities | text[] | No | The priorities kept. All when the test lead narrowed nothing. |
| reason | text | No | Why these cases are in the run. |
| added_by_member_id | bigint → member | No | |
| added_at | timestamptz | No | |
| removed_at, removed_by_member_id | | Yes | |

Constraint: `(kind = 'cases') = (key IS NULL)`. Index on `test_run_id`. Grants: changed in place.

### test_run_source_case

One case that a source chose when it was added. Primary key `(source_id, test_case_id)`. Written once. When a source is removed, its lines pass to another source that chose the same case, whatever a later import changed in the library.

### test_run_line

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| test_run_id | bigint → test_run | No | |
| test_case_id | bigint → test_case | No | |
| case_version_id | bigint → case_version | No | The version it keeps. |
| source_id | bigint → test_run_source | No | The source that holds it now. |
| tester_member_id | bigint → member | Yes | |
| assigned_at | timestamptz | Yes | |
| removed_at | timestamptz | Yes | |

Unique `(test_run_id, test_case_id)`. Index on `tester_member_id`. Partial index on `test_case_id` where `removed_at IS NULL`. Grants: changed in place.

## 6. Executions **[Built]**

### execution

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| test_run_line_id | bigint → test_run_line | No | |
| number | integer | No | 1 for the first test, then 2 for a retest. Unique with the line. |
| case_version_id | bigint → case_version | No | The version tested. |
| tester_member_id | bigint → member | No | |
| browser | text | No | As confirmed, at most 120 characters. |
| state | text | No | `open` or `closed`. |
| result | text | Yes | `passed`, `failed` or `blocked`. Set exactly when closed. |
| started_at | timestamptz | No | |
| prepared_at | timestamptz | Yes | When Prepare passed. |
| blocked_reason | text | Yes | When Prepare blocked the case. |
| blocked_note | text | Yes | |
| files_confirmed_at | timestamptz | Yes | |
| cleaned_at | timestamptz | Yes | |
| cleanup_note | text | Yes | The note to the test lead. |
| closed_at, closed_by_member_id | | Yes | |
| reopened_at, reopened_by_member_id | | Yes | |
| tab_token | text | Yes | The tab that changes the test. |
| tab_seen_at | timestamptz | Yes | |
| retest_of_ticket_id | bigint → ticket | Yes | The ticket whose fix this retest checks. **[Designed]** |

Constraints: `(state = 'closed') = (result IS NOT NULL)`, `number >= 1`, value sets for `state`, `result` and `blocked_reason`. Indexes on `tester_member_id`, `started_at`, a partial index for blocks by a down environment, and a partial index on rows with a clean-up note. Grants: changed in place.

### step_result

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| execution_id | bigint → execution | No | |
| step_number | integer | No | Unique with the execution. |
| status | text | No | `not_run`, `passed`, `failed`, `blocked` or `not_applicable`. Default `not_run`. |
| blocked_reason | text | Yes | |
| actual | text | No | At most 4,000 characters. Default empty. |
| note | text | No | At most 2,000 characters. Default empty. |
| produced_value | text | Yes | The value a produced placeholder took at this step. **[New]** |
| executed_by_member_id | bigint → member | Yes | Who set the status last. |
| updated_at | timestamptz | Yes | |

An execution gets one row for each step of its case version when it starts. Grants: changed in place.

### step_time

The seconds of one member on one step result. Primary key `(step_result_id, member_id)`. `seconds >= 0`. Index on `member_id`. Each save adds to the row of the member who saved, in one statement. The time of a step is the sum of its rows. Grants: changed in place.

### step_change

Each saved change of a step result: `step_result_id`, `member_id`, `at`, `status`, `blocked_reason`, `actual`, `note`. Index on `step_result_id`, and a partial index on `at` for blocks by a down environment. Written once.

### sent_step

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| execution_id | bigint → execution | No | |
| part | text | No | `steps`, `prepare` or `clean_up`. |
| first_step, last_step | integer | Yes | Set exactly for `steps`. `1 <= first_step <= last_step`. |
| sender_member_id | bigint → member | No | |
| receiver_member_id | bigint → member | No | Never the sender. |
| note | text | No | |
| sent_at | timestamptz | No | |
| files_confirmed_at | timestamptz | Yes | The receiver's confirmation of the files. |
| returned_at | timestamptz | Yes | |
| given_back_at | timestamptz | Yes | Never set together with `returned_at`. |
| give_back_reason | text | Yes | |

Indexes on `receiver_member_id` and `execution_id`. Grants: changed in place.

### evidence

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| step_result_id | bigint → step_result | No | |
| object_key | text | No | The key in the evidence bucket. Unique. |
| file_name | text | No | A safe form of the name, at most 100 characters. |
| content_type | text | No | From the first bytes. |
| size_bytes | bigint | No | Greater than 0. |
| sha256 | text | No | |
| uploaded_by_member_id | bigint → member | No | |
| uploaded_at | timestamptz | No | |
| withdrawn_at, withdrawn_by_member_id | | Yes | A file that the tester took away. |

Index on `step_result_id`. Grants: changed in place.

## 7. Test data of a run **[Built]**

### own_value

A value that one tester keeps for one test account. The reference called it `own_account`.

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| member_id | bigint → member | No | The tester. |
| test_data_item_id | bigint → test_data_item | No | |
| environment | text | No | |
| test_run_id | bigint → test_run | Yes | Null only for values kept before runs held their own. **[Built, legacy]** A new implementation MAY require it. |
| kind | text | No | `tenant`, `user` or `label`. |
| target_id | text | Yes | The identifier in the target. Null exactly for a label. |
| name | text | No | The name the search returned, or the label. |
| detail | text | No | Such as the mail address of a user. |
| tenant_id | text | Yes | The tenant of a user, or the tenant itself. |
| tenant_name | text | No | |
| chosen_at | timestamptz | No | |
| chosen_by_member_id | bigint → member | Yes | The test lead, when they chose for the tester. |
| removed_at | timestamptz | Yes | |

Constraints: a label has no `target_id` and needs a run. A tenant's `target_id` equals its `tenant_id`. One live row at most for each tester, item and run, by a partial unique index on rows where `removed_at IS NULL`. Grants: changed in place.

### run_data_start

How the values of one tester in one run started. Primary key `(test_run_id, member_id)`. `source` is `run` (the tester's previous run on the environment) or `books` (the defaults). `from_test_run_id` is set exactly for `run`. `started_by_member_id`, `at`. Written once.

### run_data_default

The default of each account as it stood when the run started. Primary key `(test_run_id, test_data_item_id)`. `value` is text or null. Written once. A later import changes no started run.

### run_data_preparer

The member whom the test lead named to prepare one account of a run: `test_run_id`, `test_data_item_id`, `member_id`, `note` at most 300 characters, `named_by_member_id`, `named_at`, `done_at`, `done_by_member_id`, `removed_at`. One live row for each run and item. `(done_at IS NULL) = (done_by_member_id IS NULL)`. Grants: changed in place.

### execution_value

The values that a test used, as Prepare read them. Primary key `(execution_id, position)`. Columns `name`, `value` and `own`, which says whose value it was. Written once.

## 8. Tickets **[Built]**

### ticket

| Column | Type | Null | Meaning |
|---|---|---|---|
| id | bigint identity | No | |
| key | text | No | The key that YouTrack returned. Unique. |
| test_run_id | bigint → test_run | No | The run that made it. A ticket belongs to every run whose steps it covers. |
| summary | text | No | |
| priority | text | No | The last value read, or the value sent. |
| state | text | No | The last value read, or the value sent. |
| type | text | Yes | |
| subsystem | text | Yes | |
| created_by_member_id | bigint → member | No | |
| created_at | timestamptz | No | |
| state_read_at | timestamptz | Yes | The last read. Null before the first. |
| resolved_at | timestamptz | Yes | |
| verified_at | timestamptz | Yes | |
| gone_at | timestamptz | Yes | The first read that found it gone. |

Index on `test_run_id`. Grants: changed in place.

### ticket_step

The step results a ticket covers: `ticket_id`, `step_result_id`, `link` (`created` or `joined`), `member_id`, `at`, `files` (the count sent). Unique `(ticket_id, step_result_id)`. Index on `step_result_id`. Written once.

### ticket_change

Each change of a ticket that a read saw: `ticket_id`, `at`, `state`, `priority`, `type`, `subsystem`, `resolved_at`. Index on `ticket_id`. Written once.

## 9. Feature flags of the environments **[Built]**

The reference called these switches. They serve a target that has feature flags. A target without flags leaves the tables empty.

### flag_setting

The setting of each flag on each environment. Primary key `(environment, key)`. Columns `availability` (a value of the profile, such as `default_on` or `internal`), `default_from` (a date from which a flag is on for new tenants), `platform` (boolean), `source` (`read` or `hand`), `seen_at`, `entered_by_member_id` (set exactly for `hand`), `gone_at` (a later read no longer lists it). Grants: changed in place.

### flag_change

Each change that the portal saw, and each entry by hand: `environment`, `key`, `at`, `source`, `member_id` (exactly for `hand`), and the before and after of `availability`, `default_from` and `platform`. Index on `(environment, at)`. Written once.

### flag_read

The last read of each environment: `environment` as primary key, `tried_at`, `read_at`, `problem`. Grants: changed in place.

### flag_tenant_state

The last state of a flag for one test tenant: primary key `(environment, tenant_id, key)`, `state` (`on` or `off`), `read_at`. Grants: changed in place.

### execution_flag

The flags of a test, as Prepare showed them: primary key `(execution_id, position)`, `key`, `expected` (`on`, `off` or null when unknown), `state` (`on`, `off` or null), `source`, `at`, `warning`. Written once, when the tester starts step 1.

## 10. Designed tables **[Designed]**

### test_set and test_set_case

A saved selection of cases. `test_set` holds `name`, `kind` (`list` or `rule`), the rule as `test_object_keys text[]`, `book_keys text[]` and `priorities text[]`, the creator and the time, and `removed_at`. `test_set_case` holds the cases of a list, written once with a `removed_at`. A rule is read again at each use, so new cases join by themselves.

### notification

A message to a member about new work: `member_id`, `kind` (`case_assigned`, `steps_sent`, `steps_back`, `retest_waiting`, `preparer_named`), the subject identifiers, `created_at`, `read_at`, and `sent_to_chat_at` for a chat message. My work reads it for its counters.
