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

The test step always exports the axis values from `matrix.*` (not from the inputs), so every
result in Allure TestOps carries the environment of the branch it ran in. Map the job parameters
`TESTS_OS` and `TESTS_BROWSER` to environment variables in the Allure TestOps job settings: when
failed tests are rerun, Allure TestOps passes those values back as inputs, the matrix shrinks to the
matching branch, and `allurectl watch` uses `ALLURE_JOB_RUN_ID` to run only the selected tests.
