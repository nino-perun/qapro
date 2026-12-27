# Decision log

These are the owner's decisions, one row per decision, as DEL-010 of [the delivery plan](spec/18-delivery-plan.md) asks. Rows are never deleted: a decision that is reversed gets a new row that names the one it replaces. The rows before 2026-12-13 summarise decisions made in working sessions; they are not quoted.

The open points of the books are in [books/wave-1-draft-notes.md](books/wave-1-draft-notes.md).

| No. | Date | Decision |
|---|---|---|
| 1 | 2026-12-06 | Build the portal new from the specification. Don't fork the reference code. It is coupled tightly to TQPro's environments and stack. |
| 2 | 2026-12-06 | There is no split between internal and external members. |
| 3 | 2026-12-06 | The structured test books replace `doc/features/*/test-cases.md` and `uat-test-cases.md` in TQPro, which become deprecated. |
| 4 | 2026-12-06 | Production is hosted on AWS (`ap-south-1`) in the TQPro test-plant VPC, with no path to TQPro production. It reaches the lab over Tailscale. |
| 5 | 2026-12-06 | The portal has its own front end and sign-in, and does not depend on the TQPro API server to run. |
| 6 | 2026-12-06 | Agent sweeps and automated runners run on the lab only. The agent is OpenCode with DeepSeek or Kimi. Bot runs count toward the lab gate only. |
| 7 | 2026-12-06 | Release cycle: develop and run the automated tests on the lab, then deploy to AWS testing for manual testing. Each fix is retested on the lab first. |
| 8 | 2026-12-06 | The portal is developed and tested on the lab. AWS has only a production installation. |
| 9 | 2026-12-06 | Each step records the build it passed or failed on. The environment reports its build through `build-info.json` and `system/build`. Two components are tracked: the API and `tqweb-adm`. |
| 10 | 2026-12-06 | A new import moves cases and steps that haven't been run to the latest version automatically. |
| 11 | 2026-12-06 | The language is Python with FastAPI. |
| 12 | 2026-12-06 | The name is QAPro, at `qapro.perunapps.com`. Its Keycloak is at `qa-auth.perunapps.com` and runs as a container on the portal box. Realm and client are `qapro`. The lab portal uses the realm `qapro` on `auth.vanevski.net`. |
| 13 | 2026-12-06 | QA tenants use the prefix `tqa-`. The YouTrack projects are `TQA` (production) and `TQAT` (lab). |
| 14 | 2026-12-06 | The database host is `pgdb01.dev` (PostgreSQL 16), and the lab uses PostgreSQL 16 too. Deployment is by SSH from the test-plant TeamCity agent. |
| 15 | 2026-12-06 | The order of the books: inbound groups (pilot), then outbound groups, then the other features. Go-live needs only the groups books. |
| 16 | 2026-12-07 | A `manager` manages groups like an agent. Any agent may edit any group. `finance` has no groups access for now. |
| 17 | 2026-12-12 | A MUST requirement that the code doesn't implement gets a case that is expected to fail. It is not dropped. |
| 18 | 2026-12-13 | The order of the setup: finish wave 1, build the lab portal, run wave 1 on it, then write the other waves. Wave 1 gets a dry run against the lab before the first portal run. |
| 19 | 2026-12-13 | The repository is named `qapro`. It holds the portal's code, its documents and the books, in place of the separate `tqpro-qa` repository decided on 2026-12-06. |
| 20 | 2026-12-22 | The lab portal's database goes on `dev-db03`, the lab's PostgreSQL 16 host, beside the TQPro lab databases. The lab VM runs only the portal, MinIO and Mailpit, with 2 vCPU, 4 GB and 40 GB. |
| 21 | 2026-12-22 | The lab VM is named `dev-qa02`. `dev-qa01` (VM 117 on `pmx03`) runs the original QA tool of Someli and stays as it is. |
| 22 | 2026-12-25 | The lab VM keeps the host name `dev-qa2` (not `dev-qa02`). |
| 23 | 2026-12-26 | The lab portal's address is `https://qapro.vanevski.net`. The realm `qapro` on `auth.vanevski.net` is created by the realm script with a `master` realm administrator, not with TQPro's platform service account, so no TQPro credential can manage QAPro's members (IAM-014). The realm file, the script and the sign-in rehearsal live in TQPro under `scripts/qapro/keycloak/`. |
| 24 | 2026-12-26 | The lab box has no mail catcher; Mailpit is dropped. The realm `qapro` sends its invitation mail through Zoho (`smtp.zoho.com`, 587, STARTTLS) as `odoo@peruntours.com`, the sender TQPro uses, with an app-specific password of its own so it can be revoked without touching TQPro or Odoo. The owner enters it in the Keycloak console. This changes OPS-070 and decision 20. |
| 25 | 2026-12-26 | The lab's S3 store is Garage v2.6.0, not MinIO. The free MinIO is archived and its images are gone from Docker Hub, so it gets no security fixes. Garage runs as one container on `dev-qa2`, published on 127.0.0.1 only, with the buckets named as in production. It has no bucket policies or versioning, which the lab was already not expected to prove (OPS-040). Its secrets are made on the box by the setup script, which the owner runs. This changes decision 20 and OPS-070. |
| 26 | 2026-12-26 | The YouTrack project of the product under test is `TQ` (TripQlub, the multi-tenant SaaS version), not `TLINQ` (the live single-tenant version). `TQ` gives the Subsystem values and is the project of change tickets. `TQAT` was set up with a copy of `TQ`'s Subsystem values. The service accounts read `TQ`, and `TLINQ` as long as runs name its tickets. |
| 27 | 2026-12-27 | The mockups of version 1 (`docs/mockups/index.html`) are accepted as the look and the flow of slices 1 to 8. The top bar shows each role only its pages: a tester My work, Library, Test runs and How it works; a test lead and an administrator also Readiness, Reports and Members and audit; a viewer has no My work. Readiness takes the place of Releases while TQPro names no release. The ticket panel offers the open ticket that already covers the same step. The extended Latin set of Inter is settled at deployment. |
