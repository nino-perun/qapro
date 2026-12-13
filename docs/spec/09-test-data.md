# 09. Test data

Test data is what a case acts on: test accounts, objects the case makes or changes, values the tester types, values a step produces and the state of feature flags. The portal fills each value into the steps, keeps what each test used, and never handles a secret.

## 1. The kinds of value **[Built]** and **[Designed]**

| Kind | Example | Who fills it | What the portal does |
|---|---|---|---|
| A value written in the book | The refusal sentence of a case | Nobody | Shows it with a copy button. |
| A shared test account | `ACC-OWNER` is tenant 2353 on the lab | The test lead, in the catalogue of test data | Imports it as the default of each environment. |
| A tester's own test account | An external tester's own tenant | The tester, with a search, on the page My test data | Keeps it for that tester in that run. It replaces the default. |
| An object that the case leaves unchanged | A published post that the case only opens | The test lead, as a shared test account or a literal | As a shared account. |
| An object that the case changes or uses up | A draft that the case deletes | The tester, in Prepare, with a search **[Designed]** | Says what the object is and how to make it. The tester types words of it and picks a row. |
| A new address or name for each test | A new alias address | The tester, in Prepare **[Designed]** | Warns when the value was used before on that environment. |
| A value that a step produces | The number of a new row | The tester, at that step **[Designed]** | Shows a field at the step and fills the later steps. |
| A password, a token or a one-time code | The token of an invitation mail | Nobody | Never asks for one and never keeps one. |

**TD-001** Each value to fill MUST have a short, direct explanation: what it is, where to find it and what to enter.

**TD-002** A tester MUST give an identifier of the target by a search, never by typing or pasting a number. The tester types what they know, such as a mail address, a name or words of a text. The portal takes the identifier from the row they pick.

**TD-003** On an environment that the portal cannot reach, the search does not exist. There a tester MAY type an identifier, and the case gives the query that finds it. The profile names the people who test there, usually developers only.

**TD-004** The portal MUST record every value a test used with the test, and MUST put the values into the description of a ticket.

## 2. Shared defaults **[Built]**

**TD-010** The default value of each test account on each environment comes from the catalogue file of test data. A value is `Tenant <id>`, `User <id>`, `Not set`, `New for each run` or a label for a staff identity.

**TD-011** The defaults hold no password. No password of a target test account passes between people. A tester who needs an account of their own creates it and sets its password, or staff prepare it.

**TD-012** A sweep of each environment SHOULD create the missing shared accounts and write their identifiers into the catalogue as the defaults. It is a task of the test lead, done in the library repository, not by the portal.

## 3. My test data: the values of one tester in one run **[Built]**

**TD-020** Each tester has a page My test data in each run where they hold a case. It lists the test accounts that the tester's cases in the run use, grouped by tenant: each tenant account with its user accounts under it, then the staff identities, then the identities that a case makes.

**TD-021** Each account shows what it is, how it is made, who makes it, the value and its state:

| State | Meaning |
|---|---|
| Ready | The account has a value for this tester on this environment. |
| Not set | No value. A case that uses it blocks in Prepare. |
| Choose again | The value is a user who is not in the tenant that the parent account now stands for. |
| New for each run | The case makes it. No value is kept in advance. |

**TD-022** The tester picks a tenant or a user with the search of the target adapter. The tester types at least 2 and at most 100 characters of a name or an address and picks a row.

**TD-023** The pick MUST run the search again on the server and keep only a row that the search returned, matched on both the user and the tenant. The browser cannot send an identifier of its own choice.

**TD-024** For a user account that names a tenant account in Belongs to, the search runs inside the tenant that the tenant account stands for now, for this tester. For a role, it filters by the role.

**TD-025** A user counts only in the tenant that its parent account stands for now. When the tester changes or removes the tenant, a user chosen in the old tenant stops counting. The page and Prepare show Choose again, and the case blocks until the tester chooses again. The rule is checked each time the values are read, and no row changes, so the history of the choices stays whole.

**TD-026** The shared default of a user counts only beside the shared default of its tenant.

**TD-027** For a staff identity the tester types a short label, 2 to 80 characters, such as a name and a role. The portal MUST refuse a label that holds `@` or `://`. The hint says: never a password or a key.

**TD-028** The tester MAY remove a value, which goes back to the default. A replaced or removed value keeps its row with the time.

**TD-029** The next step on the page names the first account without a value, in the order of the page.

**TD-030** A test lead MAY fill in the page of any tester of the run. The audit names the tester. The portal refuses the page of a member who holds no case in the run.

**TD-031** A closed run keeps its pages, read-only.

**TD-032** Every pick, label and removal leaves an audit row.

## 4. Where the values of a run start **[Built]**

**TD-040** Until the tester or the test lead first keeps or changes a value of a run, or the tester prepares a case of it, the values come from a source:

1. The tester's previous run on the same environment, whose start is the latest.
2. Otherwise the defaults of the books.

**TD-041** Reading the source writes nothing. The page shows where the values come from, with the buttons Keep these values and Start from the books.

**TD-042** The first change, the first Keep or the first Prepare writes the start and copies the values of the source into the run. From then on a change in another run leaves this run alone.

**TD-043** Two first changes at the same moment MUST write one start. The second waits on the primary key of the start table and copies nothing.

**TD-044** A run keeps the defaults of the books as they stood when it started, in its own table. A later import changes no started run. An account that came into the books later takes the default of now.

**TD-045** A closed run reads its source as it stood when the run closed, so a later run never changes what a closed run shows.

**TD-046** Start from the books copies nothing and records the start as `books`.

## 5. Preparers **[Built]**

**TD-050** On the page Test data of a run, the test lead names the member who prepares an account that is not ready, with a note of at most 300 characters.

**TD-051** The named member sees the account in My work, with the button It is prepared. Pressing it marks the row done with the time and the member.

**TD-052** My work also names each running run where a value of the member is missing.

**TD-053** A task in My work leaves when no case of the run needs its account any more, and comes back with such a case.

**TD-054** My work counts only the cases not started and the tests not yet past Prepare.

## 6. Feature flags **[Built]**

A target with feature flags turns behaviour on and off per tenant or for the whole platform. A case needs some flags on and others off. A flag never stops a case, but a wrong state makes its result doubtful, so the portal warns.

**TD-060** The line Uses gives the expected state of each flag: on, or off when the word `off` follows it.

**TD-061** Environment data holds the setting of each flag on each environment: its availability, the date from which it is on for new tenants, and whether it holds for the whole platform. The portal reads it through the target adapter.

**TD-062** A background task reads the flags of each reachable environment every 15 minutes, and when Prepare opens. A read keeps each setting, each change since the read before, and the time.

**TD-063** A failed read or a database fault MUST NOT end the task. The page Environment data shows the sentence of the last failure.

**TD-064** Two processes may read one environment at once, during a deployment. The write MUST take a lock of the environment, such as a PostgreSQL advisory transaction lock, so the second finds the read of the first and writes no change twice. The time of a read is taken before its call, and a read older than the one kept changes nothing.

**TD-065** The read waits for the network before it takes the lock or opens a database transaction. No connection waits on the target.

**TD-066** On an environment the portal cannot reach, a test lead enters each setting by hand. Every entry goes to the audit, and the pages mark it as entered by hand.

**TD-067** The state of a flag for a tenant follows from the availability values of the profile. In the reference: `default_on` is on for every tenant, `internal` and `on_request` are off unless the tenant's own row turns them on, and `default_on_new` is on for tenants created after `default_from`. A setting entered by hand decides the state only where the availability decides it without a tenant row. Otherwise the state stays not known.

**TD-068** A platform flag holds for every tenant. Its tenant state is never read.

**TD-069** Prepare shows each flag of the case with the expected state, the state now and the time of the read, or the mark entered by hand.

**TD-070** When the state differs from the expected state, or is not known, Prepare shows a warning in one sentence: "Flag `member_export_v1` is expected to be off but is on. You may start the test, but its result may be wrong." For a state not known: "The state of flag `x` is not known. You may start the test, but its result may be wrong."

**TD-071** Start step 1 keeps the flags and the warning with the test, written once.

**TD-072** My test data shows a step for staff beside a tenant when a flag that a case needs is not in the expected state there, or is not known. It names the shared procedure that turns a flag on or off. A platform flag never gets such a step.

**TD-073** A version imported before the format gave flag states records no state. Prepare then says "See the preconditions" for that flag.

**TD-074** The page Environment data is the fifth tab of the library. A dropdown chooses the environment. Every member reads it. It shows each flag with its setting, source and time, the newest 100 changes, and the defaults of the books. A test lead sees Read again now and, on an unreachable environment, Enter a setting.

## 7. Values of a case filled in Prepare **[Designed]**

**TD-080** Prepare shows a field for each row of the case's table Test data of the kind `object` or `new`.

**TD-081** An `object` field searches the target adapter for objects of the kind its row names after `object:`, within the tenant of the case's accounts. The tester picks a row, and the portal keeps its identifier.

**TD-082** A `new` field takes a typed value. The portal warns when the same value appears in an execution value of the same environment.

**TD-083** Start step 1 needs a value for each such field. The values go into the execution values.

**TD-084** A tester who cannot find a value presses I cannot find it, which sends Prepare to another member.

## 8. Placeholders **[New]**

**TD-090** The portal replaces each placeholder of an action, an expected result, a precondition and a postcondition with the value of the execution:

| Placeholder | Value |
|---|---|
| `{ACC-X}` | The identifier of the account for this tester in this run. |
| `{ACC-X.name}` | Its name, as the search returned it, or the label. |
| `{ACC-X.email}` | The mail address of a user. |
| `{ACC-X.tenant}` | The tenant identifier of a user. |
| `{row}` | The value of the row of the case's table Test data. |

**TD-091** A placeholder without a value shows as a marked gap, such as `{draft_b1}` highlighted, never as an empty string.

**TD-092** The ticket description fills the placeholders the same way, from the execution values.

## 9. What the target must offer

The test data rules rest on the target adapter of [11-environments-and-target-adapter](11-environments-and-target-adapter.md). In short, the target must offer:

1. A registry of test tenants and test users, so the adapter returns only them.
2. A search of test tenants by name and by the name or address of their owner.
3. A search of test users by name or address, within one tenant or role when asked.
4. A search of objects of the kinds the profile lists, by words of their text, within a tenant or a user.
5. A read of the flag settings, and the state of each flag for one test tenant, if the target has flags.
