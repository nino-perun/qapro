# 08. Evidence

Evidence is a file that shows what a step did. The portal keeps every file for good, serves it only to readers of its test run, and refuses files that are likely to leak secrets or run code.

## 1. What the portal keeps **[Built]**

**EVD-001** The portal keeps pictures, PDF files, videos and text files, up to 50 MB each. The profile MAY change the limit. The reverse proxy in front of the portal MUST admit a body slightly larger than the limit, such as 51 MB for 50 MB.

**EVD-002** The type of a file MUST come from its first bytes, never from its name or from what the browser says. The accepted kinds are:

| Kind | Recognised by | Stored type |
|---|---|---|
| PNG, JPEG, GIF, WebP picture | Its magic bytes | `image/png`, `image/jpeg`, `image/gif`, `image/webp` |
| PDF | `%PDF-` | `application/pdf` |
| MP4, WebM or QuickTime video | Its container signature | `video/mp4`, `video/webm`, `video/quicktime` |
| Text | Valid UTF-8 without a zero byte, with a name ending in `.txt`, `.log`, `.csv`, `.sql`, `.json`, `.md` or `.out`, or with no extension | `text/plain; charset=utf-8` |

**EVD-003** The portal MUST refuse a HAR file, because a HAR export of a browser's network inspector holds cookies and tokens. It refuses one by its name and by its content, when the file is JSON with a `log` that holds `entries`. The sentence reads: "The portal does not keep HAR files, because they hold cookies and tokens. Add a screenshot of the request instead."

**EVD-004** The portal MUST refuse a web page, a script and an SVG picture, which a browser would run: names ending in `.html`, `.htm`, `.xhtml`, `.svg`, `.js` and `.mjs`, and content that sniffs as one of them.

**EVD-005** The portal MUST refuse an empty file and a file over the limit, each with a sentence.

**EVD-006** The stored name is a safe form of the given name: characters outside `A-Z a-z 0-9 . _ -` become `-`, the base is cut to 100 characters and the extension to 8.

**EVD-007** The portal computes the SHA-256 of each file and stores it with its size.

## 2. The confirmation **[Built]**

**EVD-010** Before the first file of an execution, the tester MUST confirm once that the files show no password, no token and no customer data. The receiver of sent steps confirms once for those steps.

**EVD-011** The confirmation also covers customer data, because screenshots from a test environment can show data that came from production.

**EVD-012** A file sent before the confirmation is refused with the sentence that asks for it.

## 3. Storage **[Built]**

**EVD-020** The files live in a private bucket of object storage, encrypted at rest with keys that the storage service manages.

**EVD-021** Public access to the bucket MUST be blocked, and its policy MUST refuse a request without TLS.

**EVD-022** Only the server identity of the portal may put and get objects. Nobody may delete an object or a version: the policy denies it to every principal. Versioning is on.

**EVD-023** The object key is `runs/<run id>/lines/<line id>/executions/<execution id>/steps/<step number>/<16 random hex characters>-<safe name>`. The portal writes each key once and never overwrites one. The object is stored with its content type and `Content-Disposition: inline; filename="<safe name>"`.

**EVD-024** After 12 months a lifecycle rule moves an object to an archive class that still opens at once, such as S3 Glacier Instant Retrieval. No rule ever expires an object.

**EVD-025** A development box MAY use an S3-compatible store, such as SeaweedFS or MinIO, named by an endpoint setting with its own keys. The same code path serves it.

## 4. Adding a file **[Built]**

**EVD-030** A file is added by paste, by drop or by choose. The body of the request is the file itself, with its name in a header.

**EVD-031** The page MUST show a card in the list of files at once, with a spinner, the name and a bar with the share sent, then "Saving the file". The finished file replaces the card. A refusal or a lost connection removes the card and says why in a toast.

**EVD-032** The upload uses a request that reports its progress, such as XMLHttpRequest, because fetch does not report the share sent.

**EVD-033** While a file is on its way, Next step keeps the page, and the browser asks before leaving.

**EVD-034** The server puts the file into the bucket before it answers, and writes the row in the same request. A failure of the bucket writes no row.

## 5. Reading a file **[Built]**

**EVD-040** A page links each file to the portal, at `/files/{id}`. The portal checks that the reader may read the test run, then redirects the browser to a signed link that expires after five minutes.

**EVD-041** A signed link MUST NOT appear in a page, an export or a ticket. Those hold the portal link, which checks the reader again.

**EVD-042** The stored content type comes from the sniffed kind, never from the browser, so the storage service never serves a file as HTML.

## 6. Taking a file away **[Built]**

**EVD-050** The tester MAY take a file away while the execution is open. The row and the object stay, with the time and the member. The file no longer opens, counts for no requirement and appears in no export.

**EVD-051** A file sent to YouTrack stays there. Taking it away in the portal does not remove it from the ticket. The page says so before the tester confirms.

## 7. Files in a ticket and an export **[Built]**

**EVD-060** A ticket created from a step attaches the files of that step. A join attaches the files of the joining step. A file that YouTrack refuses leaves the ticket in place, and the page says which files are missing.

**EVD-061** The PDF export embeds pictures after a check by an image library and a resize to 1,400 pixels on the longest side, at most 100 pictures. A file that is not a picture, or that the library cannot read, is listed by its name with a link to the portal.
