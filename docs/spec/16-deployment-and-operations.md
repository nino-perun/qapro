# 16. Deployment and operations

The portal runs as one service on one small server, with its database on a shared database host, its evidence in object storage and its secrets in a secret store. The reference copied the deployment of an existing internal portal. This file keeps what any hosting must provide. The target profile names the actual cloud, hosts and pipeline.

## 1. The shape **[Built]**

```
 browser ──▶ edge (TLS, rate limit, challenge) ──▶ company gateway ──▶ portal box
                                                                       │  nginx :80
                                                                       │  app :8000 (systemd)
                                                                       ├──▶ database host :5432
                                                                       ├──▶ object storage (evidence, book copies, artefacts)
                                                                       ├──▶ identity provider
                                                                       ├──▶ YouTrack
                                                                       └──▶ target adapters, private network, one per environment
```

**OPS-001** One installation serves every environment of the target. It runs in the network of the company's internal tools, not inside any one test environment.

**OPS-002** The box has no public address. Its security group admits the web port from the gateway only. The metadata service requires session tokens.

**OPS-003** The server identity of the box may do four things. It puts and gets objects in the evidence bucket, with no delete. It reads the books prefix of the build bucket. It reads its own artefacts. It reads its own secret. It MUST NOT send remote commands to other boxes, and a statement denies that explicitly.

**OPS-004** A small instance serves the reference load: 2 vCPU, 2 GB of memory and a 20 GB encrypted disk.

## 2. The database **[Built]**

**OPS-010** The database lives on the company's database host, next to the databases of its other tools. A host rule admits the portal box only.

**OPS-011** Two roles exist. The owner role holds the tables and runs the migrations. The application role uses them, with the grants of [05-data-model](05-data-model.md). A setup script makes both roles without passwords. The infrastructure owner sets the passwords at a prompt, so no password is in a file, a command line or a remote command.

**OPS-012** The owner role can delete audit rows, so its password stays on the database host, or in a credential file of mode 0600 that is removed after use. The migrations run on the database host as a dedicated account.

**OPS-013** The migration script takes a lock of its own, so two migrations never run at once. Before every change of the schema, it dumps the database. A failed release takes the schema back with a downgrade to the revision before, or restores the dump.

**OPS-014** After each migration the script checks that every table belongs to the owner role and that the application role cannot delete an audit row.

**OPS-015** The backup of the database host covers the portal's database.

**OPS-016** Every migration has a downgrade. A downgrade that would lose test data refuses while the table holds rows, with a sentence.

**OPS-017** A test MUST take each new migration down and up again against a real database.

## 3. Artefacts and deployment **[Built]**

**OPS-020** A build packs one commit of the `main` branch with `git archive`, plus the wheels of the pinned dependencies, into one artefact with a build number. It refuses a build number that exists. The upload is one conditional write that the store refuses for an existing key, so two racing publishers cannot both write.

**OPS-021** A deployment, started by the pipeline through a remote command document of the cloud, takes a lock per host before it reads or changes anything. A second deployment is refused.

**OPS-022** The deployment unpacks the artefact into a staging tree owned by root and readable by the service group, builds a fresh virtual environment from the local wheels, swaps the staging tree into place with two renames, restarts the service and checks `/healthz` and `/readyz`.

**OPS-023** A failed restart, a failed check and any error after the swap all reach one rollback. It puts the previous tree back, restarts, checks that build, and exits with a distinct code when the previous build is not ready either.

**OPS-024** A failure between the two renames puts the live tree back without a restart. A later run puts back a tree left in the old place, and stops when both trees exist.

**OPS-025** Root runs no program from the virtual environment or the tree of the application.

**OPS-026** The deployment writes the environment file of the service from the secret store, and checks that every required key is present and none is empty, naming keys only.

**OPS-027** The deploy scripts live in the infrastructure repository, not in the portal's repository, so a build of the portal cannot change how the portal is deployed.

**OPS-028** Before the first real deployment, a rehearsal MUST run every deploy script in a container of the target operating system, with the real database server, the reverse proxy and the portal, and stand-ins only for the cloud command line and the service manager. The reference's rehearsal grew to 94 checks across four review rounds. Each finding became a check that failed on the old scripts and passed on the fixed ones.

**OPS-029** Every shell script passes shellcheck without a warning.

## 4. The books copy **[Built]**

**OPS-030** A build of the library repository copies the library folder of each merged commit to the books prefix, and writes the manifest last. Until that build exists, a script does the same by hand, and the infrastructure owner runs it.

**OPS-031** A lifecycle rule expires old copies, keeping the listing of the page Import small.

## 5. Object storage **[Built]**

**OPS-040** The evidence bucket follows [08-evidence](08-evidence.md), section 3: private, encrypted with managed keys, versioned, TLS only, no delete for anyone, a move to an instant-retrieval archive class after 365 days and no expiry.

**OPS-041** The bucket lives in the same region as the box.

## 6. Secrets **[Built]**

**OPS-050** One secret in the secret store holds every secret setting of the portal. The infrastructure owner writes its values. No agent writes a secret value.

**OPS-051** The secrets are: the database address of the application role, the OIDC client secret, the session secret, the YouTrack token, the token of each target adapter, and the chat token when used.

**OPS-052** The YouTrack token belongs to the service account and has the scope YouTrack only, so it can be revoked alone.

**OPS-053** Each adapter token is made once, with a cryptographic random source. Its SHA-256 goes to the target's settings, and the token to the portal's secret. A script MAY print the digest, never the token.

## 7. The address and the edge **[Built]**

**OPS-060** The portal has its own name, such as `qa.<company domain>`, behind the edge proxy and the company gateway. The gateway holds a server block for it. The edge rate-limits and challenges the sign-in path.

**OPS-061** The identity provider's client lists the exact return address, such as `https://qa.example.com/auth/callback`.

## 8. The development box **[Built]**

**OPS-070** The portal has no development installation in the cloud. Developers run it on a lab box, with the database, the identity provider, a mail catcher and an S3-compatible store in containers on that box, not on a workstation.

**OPS-071** The lab's identity provider has the same client, roles, groups, mappers and flow as production, made by the same script, plus a few lab users: one per role, and one external tester.

**OPS-072** A lab script checks the lab: the containers answer, the client exists, each lab user signs in through the portal in a real browser and lands with the right role.

**OPS-073** The integration tests run on the lab box against a throwaway database, which they drop and rebuild with the migrations.

## 9. Runbook items

**OPS-080** The repository of the infrastructure holds a runbook for the portal box: build the box, set up the database, set up the client, write the secret, deploy, roll back, restore, rotate a token, end the access of a member.

**OPS-081** Each step of the runbook that changes production needs the go of the infrastructure owner, given for that step.

**OPS-082** After a deployment, the runbook checks: `/healthz` and `/readyz` answer 200 through the edge, `/` leads to the sign-in of the identity provider with the right client and PKCE, a member signs in with the right role, and the page Import lists the copies.

**OPS-083** Before the first deployment, the runbook checks that the application role signs in to the database with the address in the secret. The reference's first deployment failed on a password that did not match.

**OPS-084** Before the identity provider script runs on production, the runbook checks that the administrator account it uses can sign in. The reference's first run stopped at its first step because that account was disabled.
