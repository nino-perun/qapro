# 11. Environments and the target adapter

The portal tests a target application that runs on several environments. It reads each environment only through a small read-only endpoint that the target exposes for it, the target adapter. This file defines the environments and the contract of the adapter. The file [examples/target-adapter.openapi.yaml](examples/target-adapter.openapi.yaml) holds the same contract as OpenAPI.

## 1. Environments **[Built]**

**ENV-001** The profile lists the environments. Each has:

| Attribute | Example | Meaning |
|---|---|---|
| Key | `development` | Stored in the database. Never changes. |
| Label | Development | Shown on the pages and used as the column name of the test data catalogue. |
| Words | development | Used inside a sentence, such as "on development". |
| Tracker value | DEV | The value of the field Environment of the QA project. |
| Deployed state | Deployed in dev | The ticket state that means a fix is there. For an environment without one, the state of another environment. |
| Base URL | `https://dev.example.com` | The address of the target there. A step's relative address becomes a link under it. |
| Reachable | Yes | Whether the portal can call the adapter there. |
| Who tests there | Everyone | Such as "developers only" for a lab. Shown in the guide. |

**ENV-002** One installation of the portal serves every environment. The environment is a field of a test run.

**ENV-003** The books do not run on production by default. A production environment MAY be listed only when the owner accepts in writing that tests change data there. The reference never listed it.

**ENV-004** Every list of environments on a page is a dropdown or a column per environment read from the profile, never a fixed set of tabs. A new environment needs no change of a page.

**ENV-005** An environment without an adapter address and token is unreachable. On it, the search does not exist, flag settings are entered by hand, and a tester MAY type identifiers, as [09-test-data](09-test-data.md) says. The pages say so in one sentence.

## 2. Why an adapter **[Built]**

The reference weighed two ways for the portal to find test accounts in the target.

| Way | Chosen | Why |
|---|---|---|
| A read-only database user on each environment | No | It needs a network path from the portal's network into each environment's database, and a database password for each environment in the portal. |
| A small endpoint of the target for the portal only | Yes | No database password leaves the target. The endpoint is ordinary code of the target, reviewed and tested there, and it filters to test data by construction. |

**ENV-010** The portal MUST NOT hold a database user of the target. It reads the target only through the adapter.

**ENV-011** The adapter is part of the target application and is built by the target team, in the target's language, through the target's normal review and release path. The portal team writes the contract and the tests the adapter must pass.

**ENV-012** The adapter MUST be live on an environment before external testers start their first run there.

## 3. The test account registry **[Built]**

**ENV-020** The target MUST keep a registry of test data: a table that names each tenant that exists for tests, and so marks every user of it as a test user. The reference used a table with one row for each test member, added when the account was created and removed with it.

**ENV-021** Every statement of the adapter MUST filter to tenants with a live row in the registry. A test MUST fail when that filter is removed.

**ENV-022** The book procedures that create test accounts MUST write the registry row, and the clean-up procedures MUST remove it. This is a rule of the books, checked by review.

## 4. Security of the adapter **[Built]**

The reference copied the checks of an existing operator endpoint of its target, which had passed a security review.

**ENV-030** The adapter answers under its own path prefix, such as `/qa/v1/`, in a router of its own. Its token opens no other endpoint of the target, and no other credential opens it.

**ENV-031** Each environment has its own token, at least 32 random bytes, encoded as hex or base64url. The portal keeps each token as a secret setting. The target keeps only the SHA-256 digest of its token in a setting.

**ENV-032** The adapter compares the SHA-256 of the presented bearer token with the digest in constant time.

**ENV-033** Where the digest setting is empty or absent, every route of the adapter answers 404, exactly as if it did not exist.

**ENV-034** A request without a token, or with a wrong one, gets 401 with no detail.

**ENV-035** The adapter SHOULD be reachable only on the private network: the portal calls each API host on its private address. The adapter MUST refuse a request that came through the public gateway, and the gateway MUST refuse the path prefix of the adapter. Both guards hold together.

**ENV-036** The adapter MUST read nothing that identifies a tenant or a user from a header of the request, such as an account header that the target's own clients send. It takes only the parameters below.

**ENV-037** The adapter writes nothing. It returns names, mail addresses, texts, dates and identifiers, never a password, a token, a key or a hash.

**ENV-038** Production gets no token unless production is a listed environment.

**ENV-039** The firewall rule that admits the portal to the private port of each API host is opened by the infrastructure owner, after the owner's go.

## 5. The contract **[Built]**, generalised **[New]**

All routes are `GET`, take query parameters and answer JSON with `Content-Type: application/json`. Text parameters are 2 to 100 characters. A search answers at most 20 rows, the newest first. The adapter escapes the wildcard characters of its database, such as `%` and `_`, before a pattern match, uses placeholders for every value, and names every column it reads.

### 5.1 `GET /qa/v1/ping`

Proves the token and the path. Answers `{"ok": true, "environment": "development"}`.

### 5.2 `GET /qa/v1/tenants?q=<text>`

Finds test tenants by their name, or by the name or mail address of their owner.

```json
{
  "tenants": [
    {"id": "2353", "name": "Rao Test Studio", "owner": {"name": "Asha Rao", "email": "asha+owner@example.com"}, "created_at": "2026-11-25T09:12:00Z"}
  ]
}
```

### 5.3 `GET /qa/v1/users?q=<text>[&tenant=<id>][&role=<role>]`

Finds users of test tenants by mail address or name, within one tenant or one role when asked. A person in several tenants is one row for each tenant.

```json
{
  "users": [
    {"id": "811", "name": "Asha Rao", "email": "asha+member@example.com", "role": "member", "tenant": {"id": "2353", "name": "Rao Test Studio"}}
  ]
}
```

The roles are the role keys of the profile.

### 5.4 `GET /qa/v1/objects?kind=<kind>&q=<text>[&tenant=<id>][&user=<id>]` **[Designed]**

Finds objects of one kind, by words of their text, within a tenant or a user. The kinds come from the profile, such as `draft` and `post`.

```json
{
  "objects": [
    {"id": "136368", "kind": "draft", "title": "Our autumn update", "excerpt": "Our autumn update brings ...", "state": "draft", "tenant": {"id": "2353", "name": "Rao Test Studio"}, "user": {"id": "811", "name": "Asha Rao"}, "updated_at": "2026-12-02T14:01:00Z"}
  ]
}
```

The reference built this for two kinds, drafts and published posts. It read the text through the same function the target uses to show a draft, so every source of draft text was found.

### 5.5 `GET /qa/v1/flags[?tenant=<id>]`

Reads every feature flag with its setting, and with a tenant its state there.

```json
{
  "tenant": "2353",
  "flags": [
    {"key": "trial_wall_v1", "availability": "default_on", "default_from": null, "platform": false, "state": "on"},
    {"key": "member_export_v1", "availability": "internal", "default_from": null, "platform": true, "state": null}
  ]
}
```

**ENV-050** `tenant` in the answer echoes the parameter, or is null without one. The portal refuses an answer whose echo differs.

**ENV-051** `state` is `on` or `off` for a tenant flag when a tenant is given, and null otherwise. A platform flag has a null state, and the portal derives it from the availability.

**ENV-052** The adapter MUST compute the state through the same function the target uses to decide each flag, never through a copy of its logic.

**ENV-053** A key appears once. The portal refuses an answer with a duplicate key or an unreadable row, and keeps the last good read.

### 5.6 Errors

| Status | Body | Portal sentence |
|---|---|---|
| 401 | none | "The portal's token for `<environment>` was refused. Tell the administrator." |
| 404 with `{"error": "unknown_tenant"}` | The tenant is not a test tenant | "This tenant is not a test tenant on `<environment>`." |
| 404 without that body | The adapter or the route does not exist there | "`<Environment>` has no read for the portal yet." |
| 400 with `{"error": "<code>", "message": "..."}` | A bad parameter | The message. |
| Network failure or timeout | - | "`<Environment>` does not answer. Try again in a moment." |

**ENV-060** The portal MUST tell an unknown tenant from a missing route only by the adapter's own error body. A bare 404 means the environment lacks the adapter or the route, which is normal while a new read rolls out environment by environment.

**ENV-061** No sentence of the portal holds the address or the token.

## 6. The portal side **[Built]**

**ENV-070** One module of the portal calls the adapter. No other module makes those calls. The layering test enforces it.

**ENV-071** Two settings name each environment's adapter: `<PREFIX>_SEARCH_<ENVIRONMENT>_URL` and `<PREFIX>_SEARCH_<ENVIRONMENT>_TOKEN`. Both or neither MUST be set. An environment without both has no search.

**ENV-072** A search call has a timeout of 5 seconds. A flag read in Prepare has 3 seconds, and the background sweep 10 seconds.

**ENV-073** The answer becomes values of the domain layer. A row with a missing identifier is dropped. A missing name becomes "Tenant 2353" or "User 811".

**ENV-074** The tests of the portal use a fake adapter that implements the same contract. The tests of the target's adapter MUST include the cases in section 7.

## 7. The acceptance tests of an adapter

The target team writes these tests in the target's own test suite. Each test MUST fail when its rule is undone.

| No. | Test |
|---|---|
| 1 | With an empty digest setting, every route answers 404. |
| 2 | Without a token, or with a wrong token, a route answers 401. |
| 3 | A request that came through the gateway is refused. |
| 4 | A tenant without a registry row is never returned, by any route. |
| 5 | A user of a tenant without a registry row is never returned. |
| 6 | `%` and `_` in `q` match only themselves. |
| 7 | A search returns at most 20 rows, the newest first. |
| 8 | `role` and `tenant` narrow the users. |
| 9 | A person in two test tenants is two rows. |
| 10 | `flags` with a tenant gives the same state as the target's own decision function, for each availability value. |
| 11 | `flags` with an unknown tenant answers 404 with the error body `unknown_tenant`. |
| 12 | No route writes. A test that counts the writes of the database during each call finds none. |
| 13 | No answer holds a password, a token or a hash, by a check of every key of the answer against a deny list. |
