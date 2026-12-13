# Test data

This page lists the test accounts and the feature flags that test cases of Acme Notes use, with the value of each account on each environment. It holds no password, no token and no mail address.

## Rules

1. No password of a test account passes between people. A tester who needs an account of their own creates it and sets the password.
2. Every test workspace has a row in the registry of test data, as SP-01 says.
3. A value is a workspace or a user by its identifier, `Not set`, `New for each run`, or a label for a staff identity.

## Test accounts: web

| Name | Kind | Role | Belongs to | Purpose | Lab | Development | User acceptance | How it is made | Who makes it |
|---|---|---|---|---|---|---|---|---|---|
| `ACC-OWNER` | tenant | | | A workspace with three notes, one of them shared. Its owner is the main person of most cases. | Tenant 118 | Tenant 2041 | Not set | Register a workspace, write three notes and share one. Staff record it with SP-01. | The tester, then staff. |
| `ACC-MEMBER` | user | member | `ACC-OWNER` | An ordinary member of the workspace of `ACC-OWNER`. | User 902 | Not set | Not set | The owner invites an address. It joins with SP-03. | The tester. |
| `ACC-MANAGER` | user | manager | `ACC-OWNER` | A manager of the workspace of `ACC-OWNER`. | Not set | Not set | Not set | The owner invites an address as a manager. It joins with SP-03. | The tester. |
| `ACC-OTHER` | tenant | | | A second workspace, for the checks of isolation. | Tenant 119 | Tenant 2042 | Not set | Register a second workspace and write one note. Staff record it with SP-01. | The tester, then staff. |
| `ACC-STAFF` | staff | | | A staff identity of the admin console. | Not set | Your own staff account | Your own staff account | A staff user of the admin console of the environment. | The administrator of the environment. |
| `ACC-NEW` | new | | | Registration. A new address for each run. | New for each run | New for each run | New for each run | A new alias of a mailbox that the tester reads. The case registers it. | The case. |

## Feature flags

| Name | Scope | What it guards |
|---|---|---|
| `shared_notes_v1` | tenant | Sharing a note with chosen members of the workspace. |
| `export_v1` | platform | The export of a workspace's notes as a file. |
