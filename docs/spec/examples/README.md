# Examples

These files show the formats of the specification on a fictional target, Acme Notes. In Acme Notes a tenant is a workspace, a user belongs to workspaces with a role, and the searched objects are notes.

| Path | What it shows |
|---|---|
| [library/](library) | A complete small library: the three catalogue files, a conventions book and a book with three cases. It passes every rule of section 8 of [03-test-library-format](../03-test-library-format.md). |
| [library/qa-copy.json](library/qa-copy.json) | The manifest that the build writes at the root of a copy. |
| [target-adapter.openapi.yaml](target-adapter.openapi.yaml) | The contract of the target adapter, from [11-environments-and-target-adapter](../11-environments-and-target-adapter.md). |

The checker and the import of a new implementation SHOULD use this library as their first test fixture, and SHOULD add a broken copy of it for each rule.
