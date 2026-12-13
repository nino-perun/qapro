# 15. Architecture

The portal is one web application with a relational database, an object store and three outside services: the identity provider, YouTrack and the target adapters. This file states the shape that every implementation keeps, whatever its language.

## 1. The reference stack, and choosing another **[Built]**

The reference copied the skeleton of an existing internal portal of the same company, and shared no code with it. Copying a reviewed skeleton saved days and brought its security reviews along.

| Part | Reference choice | What another choice must keep |
|---|---|---|
| Language and framework | Python 3.14, FastAPI | Async or threaded handling of slow outside calls. Dependencies declared per route, so a right is part of the route. |
| Pages | Jinja2 templates on the server, autoescaping on, undefined variables as errors | Server-side rendering. Autoescape always. A misspelt variable fails a test. |
| CSS and script | Bootstrap 5.3 kept in the repository, one page script | No CDN. No inline script. |
| Database | PostgreSQL with SQLAlchemy 2 and Alembic | Transactions, advisory locks, partial unique indexes, arrays or equivalents, schemas and per-table grants. |
| Outside calls | httpx, boto3 | A full HTTP client with timeouts. An S3 client that signs links. |
| Exports | openpyxl, WeasyPrint with Pillow | An xlsx writer that keeps strings as strings. An HTML-to-PDF renderer with network access off. |
| Checks | ruff, mypy in strict mode, pytest | A linter, a strict type checker and a test runner, all in one command. |
| Running | uvicorn under systemd, nginx on the box, behind the company gateway and the edge | A process manager that restarts, and a reverse proxy that sets the body limit and the headers. |

**ARC-001** The owner chooses the language and framework in the target profile. The agent SHOULD prefer the stack of an existing internal tool of the company, so the operations team knows it.

**ARC-002** Dependencies MUST be pinned with hashes, and installed only from the pinned list.

## 2. Layers **[Built]**

```
        web  ──▶  domain  ──▶  db
         │  │       │
         │  └──▶  auth ┴──▶  config
         └──▶  execution  ──▶  domain (its value types only)
```

| Layer | Holds | Never |
|---|---|---|
| config | The settings, read once from the environment, as a frozen object. | Imports any other layer. |
| db | The tables, the queries, the migrations, the start-up schema check. Returns rows and plain values. | Imports auth, domain, web or execution. Holds a business rule. |
| auth | Sign-in, sessions, CSRF, roles and rights. | Imports domain or web. |
| domain | Every rule: books, import, runs, executions, test data, tickets, reports, audit sentences. Takes values, returns values. | Imports web or execution. Calls the network. |
| execution | The calls to the outside other than the identity provider: object storage, YouTrack, the target adapters. Returns values of the domain. | Imports web or db. Writes a table. |
| web | The routes, the gate, the error pages, the templates and the file writers of the exports. | Calls the network directly. |

**ARC-010** A test MUST enforce the layers by walking the syntax tree of every module, so an import inside a function or under a type-checking guard counts too. That is how a layering rule usually breaks: someone needs one value in a hurry.

**ARC-011** Only three modules may make an HTTP call: the OIDC client, the YouTrack client and the target adapter client. Only the storage modules call object storage. The layering test lists them.

**ARC-012** The domain receives the outside as values. The import receives the files of a copy as a mapping of path to text. The ticket rules call a port, `Tracker`, that the execution layer implements.

**ARC-013** A rule that the pages show and the database enforces, such as a value set, lives once in the domain, with a CHECK constraint that a test compares.

## 3. Start-up **[Built]**

**ARC-020** The start-up runs in this order and fails loudly at the first problem:

1. Read the settings and check them.
2. Build the one database engine of the process.
3. Check that the database answers and that its schema is at the head of the migrations.
4. Install the readiness probe, the OIDC client, the template renderer and the outside clients.
5. Start the background tasks.

**ARC-021** A failure propagates, the process exits with an error, and the process manager tries again. An application that starts with broken settings fails later, somewhere unrelated.

**ARC-022** The schema check compares the revision, not the existence of tables. An application one migration behind fails later with a missing column. The check turns that into one sentence at start-up.

## 4. Settings **[Built]**

**ARC-030** Every setting is an environment variable with the prefix of the portal, such as `QA_`. On a server the deployment writes the environment file of the service from the secret store. The application itself never calls the secret store.

**ARC-031** An unknown variable with the prefix MUST stop the start. A misspelt name that is ignored is a change that did not happen, and nothing says so.

**ARC-032** Absent and empty MUST be told apart. Absent is a missing line. Empty is a line with nothing after the `=`, usually a key that exists in the secret store with no value.

**ARC-033** Every problem is named at once, so a broken file is fixed in one pass.

**ARC-034** No message ever holds a value, only the name of the variable. A database address holds a password, and a parser that quotes the address it could not read would print it.

**ARC-035** A secret is held in a wrapper type whose text form is redacted, so a log line cannot print it by accident.

**ARC-036** Settings that go together are checked together: an adapter URL without its token, or YouTrack without its token, stops the start.

The settings of the reference, renamed:

| Setting | Required | Meaning |
|---|---|---|
| `QA_PUBLIC_ORIGIN` | Yes | The address as the browser sees it. |
| `QA_DATABASE_URL` | Yes | The database, as the application role. A secret. |
| `QA_MIGRATE_DATABASE_URL` | For migrations | As the owner role. A secret. |
| `QA_TEST_DATABASE_URL` | For integration tests | A throwaway database, as its owner. A secret. |
| `QA_OIDC_ISSUER` | Yes | The issuer of the realm. |
| `QA_OIDC_CLIENT_ID` | No | Default the portal's client. |
| `QA_OIDC_CLIENT_SECRET` | Yes | A secret. |
| `QA_OIDC_SECOND_FACTOR` | No | `otp` by default, or `none`. |
| `QA_SESSION_SECRET` | Yes | Signs the sign-in cookie. At least 32 characters. A secret. |
| `QA_INTERNAL_GROUP` | No | The group of internal members. |
| `QA_BOOKS_LOCATION` | No | Where the copies are. |
| `QA_S3_BUCKET`, `QA_S3_REGION` | No | The evidence bucket. |
| `QA_S3_ENDPOINT`, `QA_S3_ACCESS_KEY`, `QA_S3_SECRET_KEY` | No | An S3-compatible store for development. The keys are secrets. |
| `QA_SEARCH_<ENV>_URL`, `QA_SEARCH_<ENV>_TOKEN` | No | The adapter of each environment. The token is a secret. |
| `QA_YOUTRACK_URL`, `QA_YOUTRACK_TOKEN`, `QA_YOUTRACK_PROJECT`, `QA_YOUTRACK_ASSIGNEE` | No | YouTrack. The token is a secret. |
| `QA_CHAT_TOKEN` | No | The chat application. A secret. **[Designed]** |

## 5. Requests and transactions **[Built]**

**ARC-040** Each request that writes runs in one database transaction. The transaction MUST commit before the response is sent. The reference first let the framework commit after the response, and the first page after a sign-in then failed with 401 in three of five sign-ins.

**ARC-041** A refusal that must keep its audit row commits that row in its own transaction before it answers.

**ARC-042** No database connection waits on an outside call. A rule that needs both reads the database, calls the outside, then writes in a short transaction, comparing again under a lock.

**ARC-043** Health has two routes without a session. `/healthz` says the process breathes and touches nothing outside, so a database outage never turns into a crash loop. `/readyz` checks that the database answers.

**ARC-044** A route that answers a browser navigation without a session redirects to the sign-in. A request without `Accept: text/html` gets 401.

## 6. Background tasks **[Built]**

**ARC-050** Two background tasks run inside the application process, each on its own task, started at start-up and cancelled at shut-down: the flag sweep every 15 minutes and the ticket sweep every 5 minutes.

**ARC-051** One failed sweep never ends its loop. A failure of the outside or of the database is logged, and the next sweep tries again.

**ARC-052** Two processes run the sweeps during a deployment. Each sweep writes under a lock that makes the second process find the work of the first, so it writes no change twice, and an older read never replaces a newer one.

**ARC-053** A later phase MAY move the sweeps to a separate worker. The locks already make that safe.

## 7. Concurrency rules **[Built]**

| Situation | Rule |
|---|---|
| Two imports | An advisory transaction lock with a fixed number. The second waits. |
| Two testers take one free case | The take locks the run row. The second gets "This case was taken." |
| A take and a close or a share | Both lock the run row, so they run one after the other. |
| Two first changes of a tester's values in a run | The primary key of the start table. The second waits and copies nothing. |
| Two saves of one step | One statement adds the seconds. The page sends one save at a time. |
| Two joins of one ticket | The join locks the ticket row until its commit. |
| Two reads of flags or tickets | A lock of the environment, or row locks in id order. Compare times under the lock. |
| Two tabs of one tester | The tab token on the execution. |

**ARC-060** Every rule of this table MUST have a test that runs two transactions against a real database.

## 8. Security headers and the proxy **[Built]**

**ARC-070** The reverse proxy on the box sets a content security policy that runs no inline script and loads nothing from another origin. It MAY allow inline styles when the templates carry style attributes.

**ARC-071** **[New]** It sets `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin` and `X-Frame-Options: DENY`, and HSTS at the edge.

**ARC-072** It admits a request body slightly larger than the evidence limit.

**ARC-073** A browser check SHOULD run the pages of three roles under the policy of the box and fail on any violation.

## 9. Logging **[Built]**

**ARC-080** Logs name the event, the member identifier and the route. They never hold a token, a password, a session identifier, a database address or the body of a file.

**ARC-081** An outside failure is logged with its kind, such as a timeout, and never with its URL when the URL holds a secret.
