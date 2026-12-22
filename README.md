# QAPro

QAPro is the QA portal for TQPro. Testers run structured test books in it, record a result and evidence for each step, open YouTrack tickets for failures, and see whether a release meets its exit criteria. It runs at `qapro.perunapps.com` (production, AWS) and on the lab VM `dev-qa02`.

This one repository holds the portal's code, its documents and the test books.

## Layout

| Folder | What | Status |
|---|---|---|
| `src/` | The portal: Python 3.14 and FastAPI | Empty until slice 1 |
| `library/` | The test books and the three catalogue files, in the format of [docs/spec/03](docs/spec/03-test-library-format.md). The portal imports a copy of this folder. | Wave 1 (inbound groups) drafted |
| `api-suite/` | Automated cases that only call the TQPro API. They are not books. | Empty |
| `tools/` | Tools for the library. `check_library.py` checks the books. | Interim checker |
| `docs/spec/` | The generic portal specification, chapters 01 to 20, with an example library | Reference |
| `docs/tqpro/` | How the spec applies to TQPro: the [plan](docs/tqpro/plan.md), the [target profile](docs/tqpro/target-profile.md) and the [spec changes](docs/tqpro/spec-changes.md) | Current |
| `docs/books/` | Review notes on the books. Files here are never imported. | Wave 1 notes |
| `docs/decisions.md` | The owner's decisions, numbered and dated (DEL-010) | Current |

The deploy scripts don't live here (OPS-027). They go in `perun-infra`, and until that repository exists, in `scripts/qapro/` of the TQPro repository.

## Branches

- `dev`: portal work lands here.
- `main`: what deploys. A change reaches `main` only through a reviewed pull request.

Book changes and portal changes go through the same branches. The builds tell them apart by path:
- A change under `library/` runs the checker and the books copy to `qa-books/`.
- A change anywhere else builds and deploys the portal.

## Checking the books

```bash
python3 -I tools/check_library.py
```

The checker prints the case count of each book and exits non-zero on any fault.
