# py-allurectl-matrices-stuff

## Running a part of the matrix

`matrix.yml` builds a 2×2 matrix from `workflow_dispatch` inputs:
`TESTS_OS` (`linux`, `windows`) × `TESTS_BROWSER` (`firefox`, `chrome`).
`linux` runs on `ubuntu-latest`, `windows` on `windows-latest`. The browser is passed to the tests
as `TESTS_BROWSER` and reported as the `browser` label.

Each axis is filtered on its own. A blank input expands to every value of that axis, a value
keeps only that one:

| `TESTS_OS` | `TESTS_BROWSER` | Jobs |
|------------|-----------------|------|
| blank      | blank           | 4 (whole matrix) |
| `windows`  | blank           | 2 (`windows` × both browsers) |
| `windows`  | `chrome`        | 1 |

One value per axis is supported. The axes are not called `OS` because Windows runners already
define an `OS` environment variable.

The test step exports the branch it runs in as `TESTS_OS` and `TESTS_BROWSER`, and the tests
report them as the `os` and `browser` labels.

### Allure TestOps setup

The same two names must be used everywhere, otherwise a rerun cannot map the environment of the
results back to the workflow inputs:

| Where | `TESTS_OS` | `TESTS_BROWSER` |
|-------|------------|-----------------|
| Workflow input | `TESTS_OS` | `TESTS_BROWSER` |
| Variable exported in the test step (branch value) | `TESTS_OS` | `TESTS_BROWSER` |
| Job parameter in Allure TestOps, mapped to | `OS` | `Browser` |
| Project settings → Environment, key mapped to | `OS` | `Browser` |

### Rerunning one branch from Allure TestOps

Every result of a full run carries the environment of its branch (`OS`, `Browser`). When failed
tests are rerun, Allure TestOps passes that environment back as `TESTS_OS` and `TESTS_BROWSER`,
the matrix shrinks to the matching branch, and `allurectl watch` uses `ALLURE_JOB_RUN_ID` to run
only the selected tests.
