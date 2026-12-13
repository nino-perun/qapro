# 04. The import

The import reads one copy of the library folder into the library of the portal. It refuses broken books, keeps every earlier version and deletes nothing.

## 1. How a copy reaches the portal **[Built]**

The reference chose object storage over an upload, for four reasons. Nobody packs files by hand. Each copy holds exactly one commit, so each case version names its commit. People and the build use the same API. And the portal opens no path for files from outside, which would need checks against harmful archives.

**IMP-001** A build of the library repository MUST copy the library folder of one commit to `<books location>/<commit>/`, where `<books location>` is a prefix in object storage, such as `s3://<build bucket>/qa-books/`.

**IMP-002** The copy MUST hold a manifest `qa-copy.json` at its root. The build writes it last, so a copy without a manifest is incomplete and the import refuses it.

```json
{
  "commit": "82bbee0c1f3e9a7d5b2c4e6f8a0b1c3d5e7f9a1b",
  "message": "Add TB-55 the posting score",
  "committed_at": "2026-12-03T16:02:11Z",
  "copied_at": "2026-12-03T16:07:40Z"
}
```

**IMP-003** The name of the copy folder is the commit, short or whole, matching `^[0-9a-f]{7,40}$`. The manifest commit MUST start with the folder name.

**IMP-004** On a development box without object storage, the books location MAY be a local folder with the same layout. The same code path reads it through the same interface.

**IMP-005** The setting `<PREFIX>_BOOKS_LOCATION` names the books location. Its last path segment MUST be the configured name, by default `qa-books`. Without the setting, the page Import says that the import is not set up.

**IMP-006** The import MUST accept a location only directly under the books location. It checks the location before it reads anything, so a caller cannot point it at another prefix of the bucket or another folder of the box.

**IMP-007** The portal's server identity MUST be allowed to read only the books prefix of the build bucket and nothing more there.

**IMP-008** The import MUST read only the files it wants: the three catalogue files and the book files of the listed collections. Every other file is ignored.

**IMP-009** The import MUST bound what it reads: at most 2 MB for one file and 30 MB for the whole copy. A larger copy is refused with a sentence. The bounds stop a broken build from filling the memory of the box.

**IMP-010** The page Import MUST list the copies with one listing of the prefix. A lifecycle rule of the bucket SHOULD expire old copies, so the listing stays small. The reference kept about 20 copies at a time.

## 2. The import API **[Built]**

```
POST /api/v1/imports
Content-Type: application/json
X-<Prefix>-CSRF: <token of the session>

{"location": "s3://build-bucket/qa-books/82bbee0/"}
```

**IMP-020** The API MUST require the right Lead tests, held by test leads and administrators.

**IMP-021** The page Import calls the same API. A later phase MAY let the build of the library repository call it after each merge, with a token of its own and no session.

**IMP-022** The answer MUST report the outcome, the counts and every fault:

```json
{
  "import_id": 41,
  "outcome": "done",
  "books_imported": 47,
  "books_refused": 1,
  "cases_new": 12,
  "cases_changed": 30,
  "cases_withdrawn": 1,
  "cases_returned": 0,
  "faults": [
    {"book": "TB-38", "case": "TC-38-04", "text": "TC-38-04: step 3: the expected result is empty."}
  ]
}
```

**IMP-023** The page of an import MUST show the same report, with the cases new, changed, withdrawn and back in the books, and every fault by book.

## 3. The rules, in the order they apply **[Built]**

**IMP-030** One import at a time. The import MUST take a lock of the database, such as a PostgreSQL advisory transaction lock, so a second import waits for the first.

**IMP-031** The three catalogue files MUST be readable, have their required columns and name each key once. Otherwise the whole copy is refused, and only the record of the refusal is written.

**IMP-032** Each book is checked with the rules of [03-test-library-format](03-test-library-format.md), section 8. A refused book keeps its earlier version, and its cases stay as they were. The other books are imported.

**IMP-033** A case gets a new version only when its content changed. Section 4 defines the content.

**IMP-034** A case keeps its key when it moves to another book. The import updates its home book and its position.

**IMP-035** A book, a test object, a procedure or a test data item that the copy no longer holds is marked as withdrawn by this import. Nothing is deleted.

**IMP-036** A case is withdrawn when no imported book holds it, unless a refused book held it before. A refused book holds what it held when it was last accepted. A case that moves into a refused book therefore shows as withdrawn until that book passes.

**IMP-037** Each withdrawal of a case MUST be written once in a table of withdrawals, for the report of this import. The report reads that table, never the current state of the case. A later import that brings a case back must not change the report of an earlier import.

**IMP-038** A withdrawn case that an imported book holds again comes back. A table of returns records it, also when its content is the same and no new version appears.

**IMP-039** The import leaves one audit row with the copy, the commit and the counts.

**IMP-040** Everything happens in one transaction. An import is written whole or not at all. The one exception is the record of a refused copy, which is written alone.

**IMP-041** A case that is new in the library gets version 1. A changed case gets the next number.

**IMP-042** A conventions book is imported as a reference page, with its body and no case.

**IMP-043** A value that the catalogue no longer sets becomes empty, never deleted.

**IMP-044** The import MUST NOT change a running test run. A run keeps the case versions and the default values it started with.

## 4. The content of a case and its change text **[Built]**

**IMP-050** The content of a case is these parts, as parsed: the title, the verified item, the test objects in order, the priority, the items of Uses as written with the word `off`, the preconditions, the rows of the table Test data, the steps with number, action, expected result and source, the postconditions, the notes, the source evidence, the line Depends on and the line Leads into.

**IMP-051** The place of a case in a book is not content. A case that only moves gets no new version.

**IMP-052** The import computes a SHA-256 over a canonical JSON form of the content and stores it with the version. Two versions are the same when the digests are equal.

**IMP-053** Each new version records what changed, in plain sentences, for the page of the import and the history of the case:

| Part changed | Sentence |
|---|---|
| Title | The title changed. |
| Verifies | The line Verifies changed. |
| Test objects | The test objects are TO-07, TO-12. |
| Priority | The priority is High. |
| Uses | The line Uses changed. |
| Preconditions | The preconditions changed. |
| Test data | The test data changed. |
| A step | Step 6 changed. Step 7 is new. Step 8 is gone. |
| Postconditions | The postconditions changed. |
| Notes | A note changed. |
| Source evidence | The source evidence changed. |
| Depends on, Leads into | The line Depends on changed. |

Several sentences join with spaces. A change that none of them names reads "The content changed."

## 5. A changed format of the books **[Built]**

The format of the books grows over time. The reference added the word `off` after flags on 28 November 2026, and two columns of the test data on 2 December 2026. Both changes taught the same lesson.

**IMP-060** A new column or a new word MUST NOT make an older copy unreadable. An older copy without the column reads it as empty.

**IMP-061** When a new part of the format records a fact that older versions did not hold, the import MUST NOT invent it for them. A version imported before the format had the fact records it as unknown, and the pages say "See the preconditions" or the like.

**IMP-062** When the same content is imported again from a copy that does write the new fact, the import MAY fill it into the existing version, without a new version. It MUST do so only when the copy writes the fact, and never from a copy that is silent about it. The reference made this mistake three times before the rule was stated.

**IMP-063** A deployment that changes the format MUST name the first copy that writes the new format. Importing an older copy after the deployment MUST still work.

## 6. The library pages **[Built]**

**IMP-070** Every member reads the library, external testers included.

| Page | Address | What it shows |
|---|---|---|
| Books | `/library` | The books by collection, with their counts of cases by priority. A search box finds cases by key, words of the title, priority, test object or verified item. At most 200 results. |
| A book | `/library/books/{key}` | The body of the book and its cases, each with its priority and test objects. A test lead sees the button Test this book. |
| A case | `/library/cases/{key}[?version=N]` | The last version, or the version asked for. All its parts. Its versions with their change text and commit. Its last results and its tickets, for those who may read them. A withdrawn case keeps its page and says so. |
| Test objects | `/library/test-objects` | The Test Object List with the count of cases of each. |
| A test object | `/library/test-objects/{key}` | Its cases, with the last result on each environment for those who read every run. A test lead sees Test this test object. |
| Shared procedures | `/library/procedures[/{key}]` | The procedures with their needs, steps and undo. |
| Test data | `/library/test-data` | The test accounts with their values on each environment, how each is made and who makes it. The flags. |
| Environment data | `/library/environment-data?environment=` | The flags of one environment, as read or entered. See [09-test-data](09-test-data.md). |
| Import | `/library/import` | The copies, the button Import, and the reports of earlier imports. Only test leads and administrators. |

**IMP-071** The markdown of the books MUST be rendered with raw HTML off. A mark such as `<B1>` outside backticks shows as text.

**IMP-072** A link between books, or to a catalogue file, MUST point into the library pages. A link to any other file of the repository shows as plain text. A link to a web address stays, with no referrer. A picture shows as its alternative text, so a page loads nothing from outside the portal.

**IMP-073** Each library page MUST read its rows in a few queries and count in memory. No query runs once for each row of a page.
