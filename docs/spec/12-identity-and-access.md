# 12. Identity and access

Members sign in through an OIDC identity provider. The portal holds sessions on the server, checks the role again on every request, and records every change in the audit. The reference used Keycloak. Any OIDC provider that offers the claims of section 2 serves.

## 1. Sign-in **[Built]**

**IAM-001** The portal is a confidential OIDC client using the authorization-code flow with PKCE, method S256. This is the only way in.

**IAM-002** Between `/auth/login` and `/auth/callback`, a short signed cookie carries `state`, `nonce` and the PKCE verifier. It is HttpOnly, Secure, SameSite=Lax, and lives at most 10 minutes. The callback deletes it as soon as it has read it, so a code cannot be used twice. A signed cookie costs no database write for abandoned sign-ins.

**IAM-003** Every validation below is mandatory. A library that "validates the token" usually checks only the signature.

| Check | What it stops |
|---|---|
| Signature, against the provider's keys, cached for one hour | A token from anyone else. |
| `iss` equals the configured issuer | A token from another realm of the same provider. |
| `aud` holds the client, and `azp` is the client when present | A token issued for another client of the same realm. |
| `exp` and `iat`, with 30 seconds of clock skew | An expired token, or one dated in the future. |
| `nonce` equals the cookie | A token replayed from another sign-in. |

**IAM-004** The identity comes from the ID token: subject, user name, full name and mail address. The roles and the groups come from the access token, which comes straight from the token endpoint over a call that the client secret authenticates. The access token is still checked for its signature, issuer, expiry, client and subject.

**IAM-005** When the second-factor setting is `otp`, the portal refuses a sign-in whose ID token claim `amr` lacks the value of the one-time code step, and asks for one more sign-in. A first sign-in that enrols the authenticator, and a password reset by mail, both end without that value in the reference's provider, so each needs that second sign-in. The setting `none` turns the check off, for a development provider without codes.

**IAM-006** The callback issues a session only after every check has passed. It creates or updates the member before it issues the session.

**IAM-007** No page says why a sign-in failed. The log says why. Two refusals of a valid account are the exception, because the member needs to know what to do:

| Case | Sentence |
|---|---|
| The member's access ended | "Your access to the portal has ended. Ask your test lead." |
| The token holds no role of the portal | "Your account has no role in the portal. Ask your test lead." |

**IAM-008** Sign-out revokes the session row and redirects to the provider's end-session endpoint with the ID token hint.

**IAM-009** The edge in front of the portal SHOULD rate-limit and challenge the sign-in path, as for other internal tools.

## 2. What the identity provider gives **[Built]**

**IAM-010** Four realm roles, one for each role of the portal, such as `qa-admin`, `qa-lead`, `qa-tester` and `qa-viewer`. Four groups give them, such as `qa-admins`, `qa-leads`, `qa-testers` and `qa-viewers`. A member gets a role only through a group.

**IAM-011** The access token holds the realm roles in its usual place, such as `realm_access.roles` in Keycloak.

**IAM-012** A group membership mapper on the client writes the claim `groups` into the access token, with full group paths. Without the mapper the claim is absent, every member counts as external, and the start-up log names the missing mapper.

**IAM-013** An internal group, named by the setting `<PREFIX>_INTERNAL_GROUP`, marks the members who work for the company. A member outside it is external.

**IAM-014** The groups of the portal MUST stay apart from the groups of any other application in a shared realm. A role of the portal must give no access elsewhere, and the reverse. A setup script MUST refuse to run when a role of the portal is composite or is held by a group of another application.

**IAM-015** An AMR mapper on the client writes `amr` into the ID token. The client signs in through a browser flow of its own, whose password step and code step are both REQUIRED and name themselves `pwd` and `otp`.

**IAM-016** The provider's administrator creates each member's account in the right groups and sends the provider's own mail with the required actions: set a password and set up the authenticator. The mail expires after 72 hours. The portal holds no credential that manages users.

**IAM-017** The provider's setup MUST be a script in the infrastructure repository, run twice in a rehearsal against a throwaway provider before it runs for real. The script passes the administrator password in an environment variable, never as an argument. It reads the browser flow of the client first. It adds each missing step to a flow of its own that exists, and refuses any other flow before changing it. A rehearsal signs in as the portal does, with PKCE, and reads the claims.

## 3. Sessions **[Built]**

**IAM-020** The session identifier is 256 random bits in a cookie named for the portal, HttpOnly, Secure and SameSite=Lax. The database stores its SHA-256, never the identifier.

**IAM-021** Expiry is enforced in the query that reads the session, not after it.

| Lifetime | Value |
|---|---|
| Absolute | 8 hours. |
| Idle | 20 minutes. |
| Role re-check | Every 10 minutes, with the refresh token. The newest refresh token that the provider sends back is kept. |

**IAM-022** The idle timeout plus the re-check interval MUST NOT exceed the idle timeout of the provider's session, 30 minutes in the reference. Otherwise a session that the portal still holds fails at the provider inside the advertised window.

**IAM-023** The page script sends a keep-alive ping on real use only, a pointer move, a key or the focus, at most once a minute. A ping on a bare timer would keep a session alive for ever and abolish the idle timeout.

**IAM-024** A re-check that fails, or that finds no role of the portal, ends the session.

## 4. CSRF **[Built]**

**IAM-030** Every request that changes something passes two checks, each covering the gap of the other:

1. A header such as `X-<Prefix>-CSRF` carries the token of the session. A cross-site form cannot read it.
2. The `Origin` header equals the configured public origin.

**IAM-031** SameSite=Lax is set on the cookies and deliberately not relied on. It is a behaviour of the browser, not a check of the server.

**IAM-032** Every change is a POST sent by the page script, which adds the CSRF header. A GET never changes anything. A filter or a search is a plain GET form.

## 5. Roles and rights **[Built]**

| Right | Administrator | Test lead | Tester | Viewer |
|---|---|---|---|---|
| Manage members, roles and the integration settings, and read the audit | Yes | No | No | No |
| End the access of an external tester | Yes | Yes | No | No |
| Lead tests: import books, build, close and reopen runs, assign cases, free a held case, reopen a test | Yes | Yes | No | No |
| Execute: test assigned or taken cases, receive sent steps, create and join tickets | Yes | Yes | Yes | No |
| Read the library | Yes | Yes | Yes | Yes |
| Read runs, tests and evidence | Every run | Every run | Own runs | Every run |
| Read all runs: the reports Release readiness, Defects, and Environment and test data | Yes | Yes | No | Yes |
| Export a run as PDF and xlsx | Yes | Yes | No | Yes |

**IAM-040** A member with several roles takes the highest: administrator, then test lead, then tester, then viewer.

**IAM-041** An external member is a tester at most. The cap only lowers: an external administrator or test lead gets the rights of a tester, and an external viewer stays a viewer. A cap that raised a role would grant rights nobody gave. The audit records the cap.

**IAM-042** A route declares the right it needs in its signature, as a dependency of the framework, so the check cannot be forgotten in the handler.

**IAM-043** On every request the gate checks, cheapest and most absolute first:

1. The member exists and the access has not ended. Otherwise the session ends.
2. The token still carries a role of the portal. Otherwise the session ends.
3. The member row follows the token. A change of role or of the internal mark is written and audited.
4. The role grants the right. Otherwise 403 with the page Not allowed.

**IAM-044** The portal checks the role on every request and does not trust the token alone. The role it decides on is the one in the member row, which the token keeps in line.

**IAM-045** The navigation shows a member only the pages their role opens. This is not a security boundary: the gate still refuses.

## 6. Members **[Built]**

**IAM-050** A member appears at the first sign-in, with the subject, user name, full name, mail address, role, internal mark, state and the times of the first and the last sign-in.

**IAM-051** Each sign-in and each re-check compares the role and the mark with the member row. A change is written and audited.

**IAM-052** A test lead or an administrator ends the access of an active external tester with one button, behind a confirmation dialog. Ending deletes nothing: the member row, the results, the evidence and the audit keep the name. Every session of the member ends at once.

**IAM-053** A member whose access ended cannot sign in. The attempt is audited. Only the identity provider's administrator can disable the account itself. The page says so.

**IAM-054** The page Members and audit lists every member with role, mark, state and last sign-in. The active external testers always stay listed, so nobody forgets them. No monthly reminder is sent.

**IAM-055** The page Members and audit is the only page that shows whether a member is external. Every other page treats members alike. A case that needs a privileged capability simply lists only the testers who may take it.

**IAM-056** The portal has no form to add a member. A card Add a member says to write to or call the identity provider's administrator, with the group to request.

**IAM-057** Internal members MAY sign in through the company's single sign-on in phase 3, brokered by the identity provider. External testers keep local accounts with a second factor.

## 7. The audit **[Built]**

**IAM-060** Every write leaves one audit row in the same transaction, so a change and its record are committed together or not at all. The exception is the save of a step field, which has its own history.

**IAM-061** A refusal of a write that matters also commits its audit row, such as a sign-in of an ended member.

**IAM-062** The row stores a code and the values its sentence needs. One module holds the sentence of each code, in plain words. A page renders the sentence from the code and the values, so a reworded sentence changes old rows too.

**IAM-063** The audit holds at least these codes. The names are a proposal, the areas are not:

| Area | Codes |
|---|---|
| Sign-in | `signed_in`, `sign_in_refused_ended`, `sign_in_refused_no_role`, `signed_out` |
| Members | `member_created`, `role_changed`, `mark_changed`, `role_capped`, `access_ended` |
| Library | `import_done`, `import_refused` |
| Runs | `run_created`, `run_described`, `source_added`, `source_removed`, `cases_assigned`, `tester_removed`, `cases_shared`, `run_started`, `run_closed`, `run_reopened`, `newer_versions_taken`, `case_taken`, `case_lost_tester` |
| Tests | the codes of section 9 of [07-execution](07-execution.md) |
| Test data | `value_chosen`, `label_kept`, `value_removed`, `values_kept`, `start_from_books`, `preparer_named`, `preparer_removed`, `prepared` |
| Flags | `flags_read_by_hand`, `flag_entered_by_hand` |
| Tickets | `ticket_created`, `ticket_joined`, `retest_state_set` |

**IAM-064** The audit page shows the newest 200 rows, with filters by member, area and day. An administrator also sees the latest six changes on the page Members.

**IAM-065** The detail of a row MUST NOT hold a secret, a token or a password. A test scans the codes and their sentences for such words.
