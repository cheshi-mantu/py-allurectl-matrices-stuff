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

All matrix jobs of one workflow run report to the same Allure TestOps job run, and `allurectl`
reports the job parameters it finds in the environment. So the test step exports `TESTS_OS` and
`TESTS_BROWSER` from the inputs only: if it exported the matrix values, every branch would overwrite
the job run parameters, the last one to report would win, and a rerun would start that branch.
The branch a job runs in is exported as `MATRIX_OS` and `MATRIX_BROWSER` and reported as the `os`
and `browser` labels of the results.

### Rerunning one branch from Allure TestOps

A rerun in Allure TestOps does not ask for parameters and does not take them from the results'
environment: the new job run gets the same parameters as the job run it reruns. So the branch must
already be fixed in the parameters of the original job run.

1. In the Allure TestOps job settings, map the job parameters `TESTS_OS` and `TESTS_BROWSER`
   to environment variables.
2. Start the full run from Allure TestOps with four environment sets
   (`linux`/`firefox`, `linux`/`chrome`, `windows`/`firefox`, `windows`/`chrome`) instead of blank
   values. Each set becomes its own job run, and each job run starts this workflow with one branch.
3. Rerun failed tests in the launch. Only the job runs that had failures are rerun, each with its own
   `TESTS_OS` and `TESTS_BROWSER`, and `allurectl watch` uses `ALLURE_JOB_RUN_ID` to run only the
   selected tests.

A launch started with blank inputs (from GitHub, or from Allure TestOps without environment sets) is
one job run for the whole matrix, and its rerun starts all four branches again.
