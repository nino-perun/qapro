# TB-00 Conventions of the web books

This book holds no test case. It says how the web books of Acme Notes are written and read. Read it before any other web book.

## 1. Where the tests run

The web books run on the lab, development and user acceptance. They never run on production.

## 2. How to read a case

1. A control is named by its visible text in bold, such as **Save**.
2. A test identifier of a page is written in backticks, such as `note-editor`.
3. A value in braces, such as `{ACC-OWNER}`, is filled in by the portal from the test data of your run.
4. A case whose title ends in "negative" checks that something is refused.

## 3. Global preconditions

1. You use a private browser window for each person of a case.
2. You read the test mailbox of the environment for invitations and codes.
