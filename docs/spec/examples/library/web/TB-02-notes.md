# TB-02 Who sees a note, and who may change it

This book is for the tester who checks who sees a note in a workspace of Acme Notes and who may change it. Read [TB-00-conventions.md](TB-00-conventions.md) first.

## TC-02-01 A member sees the shared notes of the workspace and the member's own notes

**Verifies** the rule that a member sees every shared note of the workspace and their own private notes, and no other private note.

**Test objects.** TO-02

**Priority.** High

**Uses.** ACC-OWNER, ACC-MEMBER, shared_notes_v1

**Preconditions.**

1. The workspace of `ACC-OWNER` holds three notes of its owner. One of them is shared with every member.
2. `ACC-MEMBER` holds one private note of their own.
3. You are signed in as `ACC-MEMBER`.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `shared_title` | literal | `Team plan` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open the page `/w/{ACC-OWNER}/notes`. | The list shows the note {shared_title} and the member's own note. It shows two notes in all. |
| 2 | Open the note {shared_title}. | The note opens read-only. The button **Edit** is absent. |

**Postconditions.**

1. Nothing has changed.

**Source evidence.** The page `pages/w/[id]/notes.vue` and the function `visibleNotes` of `services/notes.js`.

---

## TC-02-02 A member cannot open a private note of the owner, negative

**Verifies** the rule that a private note opens for its author alone. This is a negative case.

**Test objects.** TO-02, TO-05

**Priority.** Critical

**Uses.** ACC-OWNER, ACC-MEMBER

**Depends on** TC-02-01

**Preconditions.**

1. You are signed in as `ACC-MEMBER`.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `private_note` | object: note | A private note of the owner of `ACC-OWNER`. Write one as the owner if none exists. On the lab, find it with `SELECT id FROM note WHERE workspace_id = {ACC-OWNER} AND shared = 0 ORDER BY id DESC LIMIT 1;` |
| `refusal` | literal | `This note is not available to you.` |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open the page `/w/{ACC-OWNER}/notes/{private_note}`. | The page shows the sentence {refusal}, with the test identifier `note-refused`. The note text is absent. |
| 2 | In the network inspector, read the answer of the request `GET /api/notes/{private_note}`. | The answer has the status 404 and holds no text of the note. |

**Postconditions.**

1. Nothing has changed.

---

## TC-02-03 A new note made from a copy keeps the text and gets a new number

**Verifies** the rule that Make a copy writes a new private note with the same text.

**Test objects.** TO-02

**Priority.** Normal

**Uses.** ACC-OWNER

**Preconditions.**

1. You are signed in as the owner of `ACC-OWNER`.
2. The note {shared_title} exists.

**Test data.**

| Name | Kind | Value or explanation |
|---|---|---|
| `shared_title` | literal | `Team plan` |
| `copy_number` | produced | Step 2. The number in the address of the new note after the copy. |

**Steps.**

| # | Action | Expected result |
|---|---|---|
| 1 | Open the note {shared_title} and press **Make a copy**. | A new note opens with the title `Copy of Team plan` and the same text. |
| 2 | Read the number at the end of the address of the new note. | The number differs from the number of the note {shared_title}. |
| 3 | Open the page `/w/{ACC-OWNER}/notes/{copy_number}/sharing`. | The page says that the note is private. |

**Postconditions.**

1. Delete the note `Copy of Team plan`.
