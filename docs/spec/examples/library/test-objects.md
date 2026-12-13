# Test objects

This page is for testers, test leads and agents who write, tag or select test cases. It defines the test objects of Acme Notes and the priorities of a test case. A test object groups the test cases that touch one domain.

## How a test case uses this page

Each test case names its test objects, its priority and what it uses, in three lines after its line **Verifies**.

```
**Test objects.** TO-02, TO-05

**Priority.** High

**Uses.** ACC-OWNER, ACC-MEMBER, SP-01
```

## The Test Object List

| ID | Name | Kind | Scope | Default subsystem | Main books |
|---|---|---|---|---|---|
| TO-01 | Sign-in and registration | domain | Signing in with a password and a code, registering, resetting a password and signing out. | Web API | TB-01 |
| TO-02 | Notes | domain | Writing, editing, sharing and deleting a note. Who sees a note. | Web App | TB-02 |
| TO-03 | Workspaces and members | domain | Creating a workspace, inviting and removing members, and their roles. | Web API | TB-03 |
| TO-04 | Export | domain | The export of a workspace's notes as a file. | Jobs | TB-04 |
| TO-05 | Access control | cross-cutting | The refusals of the API: a missing sign-in, another workspace's data and a crafted request. | Web API | TB-01, TB-02 |

## Priorities

| Priority | A failure of the case would |
|---|---|
| Critical | Make the product unusable as a whole. Let one workspace read or change the notes of another. Expose a token or a password. Lose data. Stop everybody from signing in. |
| High | Make a part of the product unusable. Stop a main journey of a role with no way round it. |
| Normal | Break a feature where a way round exists, or break a secondary path. |
| Low | Show a cosmetic fault that affects no function and no data. |
