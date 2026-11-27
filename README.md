# py-allurectl-matrices-stuff

A step-by-step guide to the whole setup (GitHub side, Allure TestOps side, adapting the matrix) is
in [docs/testops-matrix-reruns.md](docs/testops-matrix-reruns.md).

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

One value per axis is supported. A blank axis is for runs started by hand from GitHub: a run started
from Allure TestOps must set both axes, otherwise its expected results get an environment no branch
reports and stay unresolved (see the guide, section 1.1). The axes are not called `OS` because
Windows runners already define an `OS` environment variable.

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

Allure TestOps reruns a job run with the parameters stored on it, and every `allurectl` report into
a job run overwrites those parameters with the reporter's `TESTS_OS` and `TESTS_BROWSER`. If all
matrix branches reported into one job run, the last branch to report would win and a rerun of any
branch would start that one. So the workflow gives every branch a job run of its own:

1. `prepare` resolves the launch shared by all branches: the launch of `ALLURE_JOB_RUN_ID` when the
   run was started from Allure TestOps, a new launch (`allurectl launch create`) otherwise.
2. Each matrix job reports with `allurectl watch --launch-id <launch> --job-run-uid
   <run>-<attempt>-<os>-<browser>`, so its job run carries only its own branch. When the run was
   started from Allure TestOps for several branches, the selected tests are taken from the original
   job run with `allurectl job-run plan` and passed to pytest through `ALLURE_TESTPLAN_PATH`.
3. `finish` stops the job run Allure TestOps created for such a multi-branch run, since no branch
   reported into it.

A run with both axes fixed (the usual rerun) is one branch and reports straight into the job run
Allure TestOps created, as a plain `allurectl watch` would.

Rerunning failed tests of one branch then starts only that branch; failed tests from several
branches start one workflow run per branch.
