# Rerunning one branch of a GitHub Actions matrix from Allure TestOps

This guide explains how to wire a GitHub Actions matrix (several OS × browser combinations, or any
other axes) to Allure TestOps so that:

- a run started from GitHub or from Allure TestOps reports every matrix branch into **one launch**;
- every matrix branch is reported as a **job run of its own** inside that launch;
- rerunning failed tests of one branch from Allure TestOps starts **only that branch** in GitHub;
- a part of the matrix (for example "only Windows") can be run by hand from GitHub with one axis
  blank, or from Allure TestOps by adding one environment set per branch in the Run dialog.

A run started from Allure TestOps must have **every axis set** (see section 1.1).

The reference implementation is [`.github/workflows/matrix.yml`](../.github/workflows/matrix.yml)
in this repository. It uses pytest with `allure-pytest`, but nothing in the scheme depends on the
test framework.

Sections marked **Allure TestOps side** are performed in the Allure TestOps UI.

---

## 1. Why a plain matrix cannot be rerun per branch

Allure TestOps starts a GitHub workflow through `workflow_dispatch` and passes the job parameters as
workflow inputs. A rerun (failed tests of a job run, a single test result, or a whole job run) takes
no new parameters: the new job run **copies the parameters of the job run that is being rerun**.

Every `allurectl watch` (or `allurectl upload`) call that reports into a job run also **overwrites that
job run's parameters** with the values it sees in its own environment. So if the four branches of a
2×2 matrix all report into the one job run that Allure TestOps created, the job run ends up with the
parameters of the branch that finished last. A rerun of *any* branch then starts *that* branch.

The fix: every matrix branch reports into a job run of its own, with its own parameters, while all
of them share one launch. Then a rerun of a branch's job run carries exactly that branch's parameters.

### 1.1 Why a run from Allure TestOps must fix every axis

When Allure TestOps starts a job run with a test selection, it creates an **expected** test result for
every selected test, with the environment of that job run. The expected result is resolved only by a
reported result with the **same** environment.

If the job run is started with `OS=linux` and no browser, its expected results have the environment
`OS=linux`. The workflow then runs two branches, which report `OS=linux, Browser=firefox` and
`OS=linux, Browser=chrome`. Neither matches, so the launch ends with three results per test: the two
real ones and an expected one that never resolves.

So, from Allure TestOps:

- a rerun always works: it copies the full parameter set of a branch's job run;
- to run several branches, add one environment set per branch in the Run dialog (for example
  `OS=linux, Browser=firefox` and `OS=linux, Browser=chrome`). Every environment set becomes a job
  run of its own, and each one starts the workflow for exactly one branch;
- the easiest way is a test plan per branch with the branch values in its executor settings
  (section 5, item 5): running the test plan starts that branch with nothing to type;
- do not start the job with an axis left blank while tests are selected.

Running a slice with a blank axis is for the manual "Run workflow" button in GitHub, where no
Allure TestOps job run and no expected results exist. The workflow still handles a blank axis coming
from Allure TestOps (path B in section 4.6) so that such a run does not break, but it leaves the
unresolved expected results described above.

## 2. Vocabulary

| Term | Meaning |
|------|---------|
| Axis | One matrix dimension, for example `TESTS_OS` or `TESTS_BROWSER`. |
| Branch | One combination of axis values, for example `linux` × `chrome`. One GitHub matrix job. |
| Job (Allure TestOps) | The GitHub workflow as registered in Allure TestOps. |
| Job run | One execution of a job in Allure TestOps. Has parameters. Here: one per branch. |
| Launch | A set of test results in Allure TestOps. Here: one per workflow run, shared by all branches. |
| Axis variable | The environment variable with the same name as the axis, holding the branch value. |

## 3. The one rule that makes it work

**Each axis has exactly one name, and that name is used in four places:**

| Place | Example for the OS axis | Example for the browser axis |
|-------|-------------------------|------------------------------|
| `workflow_dispatch` input | `TESTS_OS` | `TESTS_BROWSER` |
| Environment variable exported in the test step | `TESTS_OS=linux` | `TESTS_BROWSER=chrome` |
| Job parameter in Allure TestOps (**Allure TestOps side**) | `TESTS_OS` → shown as `OS` | `TESTS_BROWSER` → shown as `Browser` |
| Project environment variable in Allure TestOps (**Allure TestOps side**) | `TESTS_OS` → shown as `OS` | `TESTS_BROWSER` → shown as `Browser` |

Why: Allure TestOps builds the environment of a test result from the project environment
variables matched against the variables allurectl sends. The job run parameters are set by allurectl
from the same variables. A rerun sends the job run parameters back as workflow inputs. If any of the
four names differs, the chain breaks: either the results have no environment, or the rerun sends
blank inputs and the whole matrix runs.

Do not use `OS` as an axis name: Windows runners already define `OS=Windows_NT` and it would shadow
the matrix value.

## 4. GitHub side

### 4.1 Secrets

Create two repository secrets (Settings → Secrets and variables → Actions):

| Secret | Value |
|--------|-------|
| `ALLURE_ENDPOINT_TESTING` | Allure TestOps URL, for example `https://testops.example.com` |
| `ALLURE_TOKEN_TESTING` | An API token of a user with access to the project |

The workflow passes them to `allure-framework/setup-allurectl`, which installs `allurectl` and
exports `ALLURE_ENDPOINT`, `ALLURE_TOKEN` and `ALLURE_PROJECT_ID`. Replace `16581` in the workflow
with your project id.

### 4.2 Workflow inputs

Declare one input per axis plus the two service inputs Allure TestOps fills in:

```yaml
on:
  workflow_dispatch:
    inputs:
      TESTS_OS:
        description: "TESTS_OS axis value (linux, windows). Leave blank to run every value."
        required: false
        default: ""
      TESTS_BROWSER:
        description: "TESTS_BROWSER axis value (firefox, chrome). Leave blank to run every value."
        required: false
        default: ""
      ALLURE_JOB_RUN_ID:
        description: "ALLURE_JOB_RUN_ID service parameter. Leave blank."
        required: false
      ALLURE_USERNAME:
        description: "ALLURE_USERNAME service parameter. Leave blank"
        required: false
```

- Axis inputs are plain strings, not `choice`: Allure TestOps sends whatever the job run parameter
  holds, and a blank value must be allowed to mean "every value of this axis".
- `ALLURE_JOB_RUN_ID` and `ALLURE_USERNAME` must exist with exactly these names; Allure TestOps sets
  them when it starts the workflow. A run started by hand from GitHub leaves them blank.

Any other inputs (here `TESTS_SUCCESS`, which controls how the demo tests behave) are optional and
unrelated to the scheme.

### 4.3 Workflow-level environment

```yaml
env:
  ALLURE_RESULTS: "allure-results"
  ALLURE_JOB_RUN_ID: ${{ inputs.ALLURE_JOB_RUN_ID }}
  SINGLE_BRANCH: ${{ inputs.TESTS_OS != '' && inputs.TESTS_BROWSER != '' }}
```

`SINGLE_BRANCH` is `true` when every axis input is set, that is when the run is exactly one branch.
With more axes, extend the condition with `&& inputs.<AXIS> != ''` for each of them.

### 4.4 Matrix: filter each axis by its input

```yaml
strategy:
  fail-fast: false
  matrix:
    TESTS_OS: ${{ fromJSON(inputs.TESTS_OS && format('["{0}"]', inputs.TESTS_OS) || '["linux","windows"]') }}
    TESTS_BROWSER: ${{ fromJSON(inputs.TESTS_BROWSER && format('["{0}"]', inputs.TESTS_BROWSER) || '["firefox","chrome"]') }}
```

Each expression reads: if the input is non-blank, the axis is a one-element list with that value;
otherwise it is the full list. The axes are filtered independently, so:

| `TESTS_OS` input | `TESTS_BROWSER` input | Branches run |
|------------------|-----------------------|--------------|
| blank | blank | 4 (whole matrix) |
| `windows` | blank | 2 (`windows` × `firefox`, `windows` × `chrome`) |
| blank | `chrome` | 2 (`linux` × `chrome`, `windows` × `chrome`) |
| `windows` | `chrome` | 1 |

One value per axis input is supported. Rows with a blank axis are meant for the manual "Run
workflow" button in GitHub; a run from Allure TestOps sets every axis (section 1.1). Keep
`fail-fast: false`, otherwise one failing branch cancels the others and their job runs stay open.

Pick the runner from the axis value when the axis is the OS:

```yaml
runs-on: ${{ matrix.TESTS_OS == 'windows' && 'windows-latest' || 'ubuntu-latest' }}
defaults:
  run:
    shell: bash
```

`shell: bash` makes the same scripts run on Windows (Git Bash) and Linux.

### 4.5 Job `prepare`: one launch for all branches

Runs before the matrix and outputs the launch id every branch reports into.

```yaml
prepare:
  runs-on: ubuntu-latest
  outputs:
    launch_id: ${{ steps.launch.outputs.launch_id }}
  steps:
    - uses: allure-framework/setup-allurectl@v1.0.3
      with:
        allure-endpoint: ${{ secrets.ALLURE_ENDPOINT_TESTING }}
        allure-token: ${{ secrets.ALLURE_TOKEN_TESTING }}
        allure-project-id: 16581
    - name: Resolve launch
      id: launch
      run: |
        if [ -n "$ALLURE_JOB_RUN_ID" ]; then
          launch_id=$(allurectl job-run env --job-run-id "$ALLURE_JOB_RUN_ID" | sed -n 's/^ALLURE_LAUNCH_ID=//p')
        else
          launch_id=$(allurectl launch create \
            --launch-name "${GITHUB_REPOSITORY} - ${GITHUB_WORKFLOW} #${GITHUB_RUN_NUMBER}" \
            --launch-tags "matrix,${TESTS_SUCCESS}" \
            --format ID --no-header)
        fi
        echo "launch_id=${launch_id}"
        test -n "$launch_id"
        echo "launch_id=${launch_id}" >> "$GITHUB_OUTPUT"
```

- Started from Allure TestOps: the job run already belongs to a launch; `allurectl job-run env`
  prints it as `ALLURE_LAUNCH_ID=<id>`.
- Started from GitHub: a new launch is created with `allurectl launch create`. Name and tags are
  free to change.

`allurectl job-run env` needs `ALLURE_PROJECT_ID`; the setup action exports it.

### 4.6 Job `matrix-tests`: report every branch into its own job run

The test step chooses one of three paths:

```bash
if [ -n "$ALLURE_JOB_RUN_ID" ] && [ "$SINGLE_BRANCH" = "true" ]; then
  # (A) One branch, started from Allure TestOps (the usual rerun).
  # Report straight into the job run Allure TestOps created; allurectl takes the test plan from it.
  allurectl watch -- pytest
  exit 0
fi

if [ -n "$ALLURE_JOB_RUN_ID" ]; then
  # (B) Several branches, started from Allure TestOps with an axis left blank (not recommended,
  # see section 1.1). Take the selected tests from the original job run, but report into
  # a job run of this branch.
  allurectl job-run plan --job-run-id "$ALLURE_JOB_RUN_ID" --output-file testplan.json
  if [ -s testplan.json ] && grep -q '"id"' testplan.json; then
    export ALLURE_TESTPLAN_PATH="$PWD/testplan.json"
  fi
  unset ALLURE_JOB_RUN_ID
fi

# (B) and (C) Started from GitHub, or several branches from Allure TestOps: a job run per branch.
allurectl watch \
  --launch-id "$LAUNCH_ID" \
  --job-run-uid "${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}-${TESTS_OS}-${TESTS_BROWSER}" \
  --job-run-name "${GITHUB_WORKFLOW} #${GITHUB_RUN_NUMBER} (${TESTS_OS}, ${TESTS_BROWSER})" \
  --job-run-url "${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/actions/runs/${GITHUB_RUN_ID}" \
  -- pytest
```

with the step environment:

```yaml
env:
  LAUNCH_ID: ${{ needs.prepare.outputs.launch_id }}
  TESTS_OS: ${{ matrix.TESTS_OS }}
  TESTS_BROWSER: ${{ matrix.TESTS_BROWSER }}
```

What each piece does:

- **`TESTS_OS` / `TESTS_BROWSER` from `matrix.*`**: the branch value, under the axis name. allurectl
  sends these to Allure TestOps, where they become the job run parameters and the result environment
  (section 3). Never export the raw inputs here: in a multi-branch run they are blank.
- **`--job-run-uid`**: without `ALLURE_JOB_RUN_ID`, allurectl finds or creates a job run by this UID.
  Including the branch values makes the UID unique per branch, so every branch gets its own job run.
  `GITHUB_RUN_ATTEMPT` keeps a GitHub-side "Re-run jobs" from reusing the old job run.
- **`--launch-id`**: puts all those job runs into the launch resolved by `prepare`.
- **`--job-run-name` / `--job-run-url`**: cosmetic, so the job run in Allure TestOps is recognisable
  and links back to the workflow run.
- **`unset ALLURE_JOB_RUN_ID`** in path (B): otherwise allurectl would report into the job run
  Allure TestOps created, and all branches would overwrite its parameters again.
- **`allurectl job-run plan`** in path (B): when the user selected specific tests in Allure TestOps
  (for example failed tests of two branches), the selection lives in the original job run. The plan
  is written to a file and handed to the test framework through `ALLURE_TESTPLAN_PATH`
  (allure-pytest, allure-junit5 and other Allure adapters honour it). An empty plan (no test
  selected, just an environment set) is not exported, so every test runs.

Path (A) is a plain `allurectl watch`: Allure TestOps created exactly one job run for exactly one
branch, so reporting into it is correct and the test plan is picked up automatically. This is the
only path a run from Allure TestOps should take; path (B) is a safety net for a run with a blank
axis, which leaves unresolved expected results (section 1.1).

### 4.7 Job `finish`: close the job run Allure TestOps created

In path (B) nobody reports into the job run Allure TestOps created, so it would stay "in progress".

```yaml
finish:
  if: always() && inputs.ALLURE_JOB_RUN_ID != '' && (inputs.TESTS_OS == '' || inputs.TESTS_BROWSER == '')
  needs: matrix-tests
  runs-on: ubuntu-latest
  steps:
    - uses: allure-framework/setup-allurectl@v1.0.3
      with:
        allure-endpoint: ${{ secrets.ALLURE_ENDPOINT_TESTING }}
        allure-token: ${{ secrets.ALLURE_TOKEN_TESTING }}
        allure-project-id: 16581
    - run: allurectl job-run stop --job-run-id "$ALLURE_JOB_RUN_ID"
```

The condition is "started from Allure TestOps and not a single branch", that is the negation of
path (A). With more axes, add `|| inputs.<AXIS> == ''` for each.

### 4.8 Tests: report the axis values as labels (optional)

The result environment comes from the axis variables, not from labels, so this part is optional. It
only makes the branch visible inside each result. In `conftest.py`:

```python
import os, platform, allure, pytest

@pytest.fixture(autouse=True)
def _branch_labels():
    allure.dynamic.label("os", os.environ.get("TESTS_OS") or platform.system().lower())
    browser = os.environ.get("TESTS_BROWSER")
    if browser:
        allure.dynamic.label("browser", browser)
    yield
```

## 5. Allure TestOps side

> Screenshots to be added. Each item below lists what the screenshot should show.

1. **Job**: the GitHub Actions integration is set up for the project and the workflow is added as a job by Allure TestOps automatically on 1st workflow execution.
   ![](./img/project-jobs-created-job.png)
2. **Job parameters**: one parameter per axis. Name is the axis name (`TESTS_OS`, `TESTS_BROWSER`),
   mapped to the environment variable shown in the UI (`OS`, `Browser`). Default values blank.
   ![](./img/project-jobs-job-with-matrix.png)
3. **Project environment variables**: the same axis names, mapped to the same display names.
   ![](./img/project-environment-schema.png)
4. **Run dialog**: how to start the job for one or several branches. Every environment set added in
   the dialog produces a job run of its own, and every set must fill in **both** `OS` and `Browser`
   (section 1.1).
   ![](./img/project-jobs-job_runs-one-matrix-vector.png)
5. **Test plans, one per branch**: the convenient way to start a branch. A test plan stores its
   executor settings (the job and the values of its parameters), so create one test plan per
   branch: `linux` + `chrome`, `linux` + `firefox`, `windows` + `chrome`, `windows` + `firefox`,
   each with the job `matrix` and both parameters filled in. Running the test plan then starts
   exactly that branch; no values to type in the Run dialog, and no risk of leaving an axis blank.
   <!-- screenshot: Test plans → "linux + chrome" → Executor settings: job matrix, OS=linux, Browser=chrome -->
   <!-- screenshot: Test plans list with the four per-branch plans -->
6. **Launch view**: the launch contains one job run per branch, each with its own parameters, and
   the rerun of a branch starts only that branch.
   <!-- screenshot: Launch → Job runs tab: four job runs named "matrix #N (linux, firefox)" etc. -->
   <!-- screenshot: Launch → failed test of one branch → Rerun → resulting GitHub run with one job -->

## 6. Scenarios

| Started from | Inputs | Path | Job runs in the launch |
|--------------|--------|------|------------------------|
| GitHub, "Run workflow" | axes blank | C | 4, one per branch, in a new launch |
| GitHub, "Run workflow" | `TESTS_OS=windows` | C | 2 (`windows` × both browsers), in a new launch |
| Allure TestOps, Run, `OS=linux`, `Browser=chrome` | both set | A | 1, the job run Allure TestOps created |
| Allure TestOps, Run, two environment sets `linux`/`firefox` and `linux`/`chrome` | both set, per set | A, twice | 2, one workflow run per environment set |
| Allure TestOps, run the test plan `linux + chrome` | both set (from the test plan's executor settings) | A | 1, only the tests of the plan, only that branch |
| Allure TestOps, rerun failed tests of the `linux`/`chrome` job run | both set (copied) | A | 1, only the selected tests, only that branch |
| Allure TestOps, rerun failed tests of two branches | one rerun per branch | A, twice | one workflow run and one job run per branch |
| Allure TestOps, Run, `OS=linux` only (not recommended) | `TESTS_OS=linux` | B + finish | 2 per branch, plus the closed one Allure TestOps created; its expected results stay unresolved |

## 7. Adapting to your own matrix

Follow these steps for every axis; the checklist is written so it can be executed mechanically.

1. **Choose the axis name.** Upper-case, prefixed, unique on all runners (`TESTS_OS`, not `OS`).
2. **GitHub, inputs:** add a `workflow_dispatch` input with that name, `required: false`,
   `default: ""`, listing the allowed values in the description.
3. **GitHub, `SINGLE_BRANCH`:** add `&& inputs.<AXIS> != ''`.
4. **GitHub, matrix:** add
   `<AXIS>: ${{ fromJSON(inputs.<AXIS> && format('["{0}"]', inputs.<AXIS>) || '[<all values>]') }}`.
5. **GitHub, test step `env`:** add `<AXIS>: ${{ matrix.<AXIS> }}`.
6. **GitHub, `--job-run-uid` and `--job-run-name`:** append `-${<AXIS>}` and `, ${<AXIS>}`.
7. **GitHub, `finish` condition:** add `|| inputs.<AXIS> == ''`.
8. **Allure TestOps, job parameters:** add a parameter named `<AXIS>`, mapped to a display name.
9. **Allure TestOps, project environment:** add a variable named `<AXIS>` with the same display name.
10. **Tests (optional):** read `<AXIS>` from the environment and attach it as a label.

To add a value to an existing axis, only the full list in step 4 (and the runner selection, if the
axis is the OS) changes. Allure TestOps needs no change: parameters are free-text.

Invariants to check after any edit:

- The set of axis names in inputs, matrix, test step `env`, job run UID, `SINGLE_BRANCH`, `finish`
  condition, Allure TestOps job parameters and project environment is identical.
- The test step never exports an axis variable from `inputs.*`, only from `matrix.*`.
- `ALLURE_JOB_RUN_ID` is used by allurectl only in path (A).
- The `--job-run-uid` differs between any two branches of one workflow run attempt.

## 8. Verifying a setup

1. Start the workflow from GitHub with all axes blank. In Allure TestOps the new launch must have one
   job run per branch; open each and check its parameters show that branch's values.
2. Open a failed (or any) test result of one branch that did **not** finish last, and rerun it.
   GitHub must start a workflow run with exactly one matrix job, for that branch. The GitHub run log
   prints `Job Run params [...]` with the inputs it received.
3. Start the job from Allure TestOps with two environment sets, both axes filled in each. GitHub
   must start two workflow runs with one matrix job each; the launch gets one job run per set, and
   no expected results stay unresolved.
4. Start the workflow from GitHub with one axis set. GitHub must run only that slice, in a new
   launch with one job run per branch.

Symptoms and causes:

| Symptom | Cause |
|---------|-------|
| Rerun of one branch starts the whole matrix | Allure TestOps sent blank axis inputs: job parameter names differ from the input names, or the branches reported with different variable names. |
| Rerun of one branch starts another branch | Several branches reported into one job run (missing `--job-run-uid`, or `ALLURE_JOB_RUN_ID` not unset in path B). |
| Results have no environment | Project environment variable names differ from the variables exported in the test step. |
| A test shows an extra expected result that never resolves | The job was started from Allure TestOps with an axis left blank; the expected result has a partial environment no branch reports. Start with every axis set, one environment set per branch (section 1.1). |
| `allurectl job-run env` fails with "project with id 0 not found" | `ALLURE_PROJECT_ID` is not set in the `prepare` job. |
| All job runs land in separate launches | `prepare` output not passed, or `--launch-id` missing. |

## 9. allurectl commands used

| Command | Purpose |
|---------|---------|
| `allurectl job-run env --job-run-id <id>` | Prints `ALLURE_LAUNCH_ID=<launch>` and other variables of a job run. |
| `allurectl job-run plan --job-run-id <id> --output-file <file>` | Writes the test plan (selected tests) of a job run as JSON. |
| `allurectl job-run stop --job-run-id <id>` | Closes a job run. |
| `allurectl launch create --launch-name <n> --launch-tags <t> --format ID --no-header` | Creates a launch and prints only its id. |
| `allurectl watch --launch-id <l> --job-run-uid <uid> --job-run-name <n> --job-run-url <u> -- <cmd>` | Runs the tests and reports them into the job run `<uid>` of launch `<l>`, creating it if needed. |
| `allurectl watch -- <cmd>` | With `ALLURE_JOB_RUN_ID` set: reports into that job run and applies its test plan. |
