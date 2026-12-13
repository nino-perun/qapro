# Shared procedures

This page holds the blocks of steps that several test cases of Acme Notes repeat. A case names the procedures it uses in its line **Uses.** The portal shows a procedure inline as one step with its sub-steps.

## SP-01 Record a test workspace in the registry

**Needs.** database. Only staff hold a database session on the test environments.

**Steps.**

1. Find the identifier of the workspace on its settings page, under About.
2. Write its row in the registry of test data.

   ```sql
   INSERT INTO test_workspace (workspace_id, note)
   VALUES ({tenant}, 'QA portal');
   ```

**Undo.** Remove the row when the workspace is closed.

```sql
DELETE FROM test_workspace WHERE workspace_id = {tenant};
```

**Source.** Written on 4 December 2026 for the first books.

## SP-02 Turn a flag on or off for one workspace

**Needs.** database.

**Steps.**

1. When the workspace holds no row for the flag, write one. The value 1 turns the flag on and the value 0 turns it off.

   ```sql
   INSERT INTO workspace_flag (workspace_id, flag_id, enabled)
   SELECT {tenant}, id, 1 FROM flag WHERE flag_key = '{flag}';
   ```

2. When the workspace already holds a row, update its column `enabled` instead.
3. A person who is signed in signs in again before the product shows the change.

**Undo.** Remove the row that step 1 wrote, or set the column back to its earlier value.

**Source.** Written on 4 December 2026 for the first books.

## SP-03 Join a workspace from an invitation

**Needs.** browser.

**Steps.**

1. Open the invitation mail in the test mailbox and press **Join the workspace**.
2. Set a password of your own. Never share it.
3. Answer the terms with **I agree**.

**Undo.** The owner removes the member from the workspace.

**Source.** Written on 4 December 2026 for the first books.
