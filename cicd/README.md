Picture this => `Developer A` pushes a commit to Git, connect to the server through ssh and put the latest code into the server. Then a restart. But they forget that a new package was added on Monday. The app goes down for everyone. 

> Nobody can tell which change broke it, or when, or why, and the team spends Friday evening tracking down a problem that could have been caught automatically.

Now picture the same change going through a CI/CD system. The moment Developer A pushes, an automated process checks out the code, installs dependencies, runs checks, runs tests, builds the app, and ships it if everything passes. Manual SSH is gone. The "it works on my machine" problem is gone. Every change has a visible green or red status, so the whole team sees exactly what happened.

## Concept

There is a concept called `Integration hell`, where teams often works on different feature branches over the week. Merging becomes a huge task. This leads to more bugs in the system. Testing might get weak and users might be the one who finds the bug after we deploy the app into production.

When deploying is painful, teams deploy less often. Less frequent deployment means bigger releases with more changes bundled together. Bigger releases mean more bugs, and more bugs mean more fear, so deployments become even rarer. 

> CI/CD exists to reverse that cycle by making merges small and frequent, verification automatic, and shipping boring and repeatable.

**Continuous Integration**

Continuous Integration (CI) requires developers to integrate code into a common branch (typically main) regularly. Prior to being integrated, the code will be subject to a set of automated processes. It is an accepted team norm that the build should not be broken as a result of this. As a result, each time a developer pushes code to the repository, and for each Pull Request generated, the code will have its required 3rd party packages installed, have various static analysis and test(s) executed, and be built. It should therefore be apparent to the whole team if there are any issues with the code, rather than being identified by an end-user. Because the code is integrated regularly, any resulting merge conflicts should be minor, and any bugs introduced will be easily attributable to the recent integration(s).

**Continuous Delivery and Deployment**

> Continuous Delivery and Continuous Deployment (both commonly referred to as CD)

CD picks up where CI finishes i.e. code has been successfully processed through the CI processes. From this point, Continuous Delivery ensures that the code is always in a releasable state, and a single action is required to deploy the code. Continuous Deployment takes this further, such that all code which passes through the CI/CD processes is deployed to the customer. Continuous Delivery will be appropriate where the release of software is controlled and possibly subject to approval, whereas Continuous Deployment may be suitable if the team are confident that they have sufficient tests in place to protect the integrity of their software as it is changed. The pipeline is almost identical in both cases, and only who presses the final button changes.

For example, for continuous delivery a human will pull the trigger to deploy the code. For continous deployment the production release it automatic.

**Mental Model**

Think of a CI/CD pipeline as a car assembly line. Raw material enters when a developer pushes a commit. Automated inspectors check it along the way: lint, tests, and build. A passing car leaves the factory, and a failing car is pulled off the line and sent back. The quality gate at a factory is a good comparison for CI: your commit does not reach the floor until it passes inspection.

### Why Fast Feedback Matters

Automation allows us to get feedback on our changes quickly. If we discover a defect during the PR process we've lost (say) a few minutes. If it's in staging then we've lost part of a day. In live we risk losing the confidence of our customers (and revenue)! Therefore, CI/CD serves to reduce the time that elapses between us introducing an error and becoming aware of it, and so enables us to deploy frequently with acceptable risk.

### Branching Strategies

Two branching patterns come up most often in real jobs. They share the same CI ideas and differ in how they manage releases.

#### GitHub Flow

GitHub Flow is common in startups and most web teams. The rule is that `main` is always deployable. Every piece of work happens on a short-lived feature branch, such as `feature/login` or `fix/cart-total`. Changes reach `main` only through a Pull Request, called a PR, and a PR must pass automated checks and get code review before merging.

The lifecycle is simple. You branch from `main` with `git checkout -b feature/login`, make small commits, push the branch with `git push -u origin feature/login`, and open a PR on GitHub. The pipeline runs automatically on the PR, a teammate reviews the diff, and once the checks are green and the review is approved, you merge, delete the branch, and move on. Short-lived branches keep diffs small and keep risk low.

> Though `git switch -b feature/login` creates a new branch, it is considered legacy command. The modern way, we use `git checkout -c feature/login`

#### GitFlow

GitFlow is common in larger teams that follow scheduled release cycles. It uses several long-lived branches: `main` for the production state, `develop` for integrating upcoming work, `release/*` for preparing a release, and `hotfix/*` for urgent production fixes.

It suits teams that need to support multiple release versions at once, batch work into scheduled releases, or keep explicit and auditable release and hotfix paths. It is heavier for teams that want to deploy continuously, because long-lived `develop` branches drift from `main`, and more branches mean more merges, more rules, and more ceremony. GitHub Flow optimizes for shipping continuously, while GitFlow optimizes for controlling scheduled releases. The CI ideas stay the same either way.

#### Branch Protection Rules

It can block direct pushes to `main`, require a pull request, require status checks to pass before merging, require at least one approving review, and optionally require branches to be up to date or conversations to be resolved.

Branch protection is the mechanical enforcement of "don't break the build." A red check is not just a suggestion or a comment. It actively prevents the merge.

#### Merge vs Rebase

There are two ways to incorporate changes from one branch to another in Git. Merging adds a commit to 'main' to join the two branches, leaving the history intact to show when the change was made. Rebasing moves each commit on your branch to the tip of 'main', typically resulting in a cleaner history.

Either way, it's best to integrate changes to 'main' frequently to minimize the chance and severity of conflicts. The longer two branches are allowed to diverge, the more likely, and more difficult to resolve, conflicts will be.

In general, it's best to merge if you want to show the progression of your work. Rebasing may be appropriate prior to merging a branch to 'main' to tidy up the branch's history. Altering commits others have based work on is not advisable.

### How Large Companies Build Pipelines

Netflix, Meta, and Amazon make many thousands of deploys each day. These companies implement many controls to minimize the impact of any given change. Changes are made on short-lived branches with very small commits. Extensive testing is done at many levels, including unit, integration, and end-to-end, to provide rapid feedback on each change. Changes are first deployed to a small percentage of users in a `canary release`. If all looks well, the change is gradually rolled out to more users. If not, the change is immediately rolled back. Other controls these companies use include feature flags to enable and disable features without redeploying, and various means to collect and display information to assist in troubleshooting.

There are a few terms one should be familiar with when reading about release processes. An artifact is what is deployed, for example, a Docker image or build bundle. Staging is an environment very similar to production used to do final testing before a change is made available to users. With `blue-green deployment`, two identical environments are used. Traffic is switched from one to the other to implement a change. If there are problems, traffic is switched back. Rollback refers to reverting to the previous working version. A feature can be enabled or disabled with a feature flag, without having to redeploy the application.

Pipelines typically have many stages. Code is pushed or a pull request is created to start the pipeline. Various checks and tests are then run, including linting and static analysis, unit, integration, contract, and end to end tests. Next, vulnerabilities are scanned for in the project's dependencies, container images, and secrets. Code is compiled and a Docker image is built and tagged with the commit hash. The resulting artifact is deployed to staging and smoke tests are run. From there, the release is deployed to production using either a canary or blue-green deployment. After release, monitoring and alerting are in effect to detect and possibly roll back a bad release. You won't implement all of these stages in this lab. You will create a pipeline with install, check, test, build, and mock deploy stages.

There are three main CI tools you are likely to encounter, GitHub Actions, GitLab CI, and Jenkins. GitHub Actions is integrated with GitHub and uses YAML to define workflows. There is also a large library of actions you can use in your workflows. GitLab CI is also integrated with GitLab and uses a file named .gitlab-ci.yml to define your CI pipeline. Jenkins is the oldest of the three and is installed and run on your own server. It is also very extensible via plugins. From a job interviewing standpoint, it is to your advantage to be familiar with any of these as the concepts are the same. Regardless of which one you use, you will have workflows made up of jobs and stages to produce artifacts which may be used by subsequent jobs. You will also use secrets to access various resources to deploy to. Ultimately your pipeline will either succeed or fail and that result will be displayed.

## Practice GitHub Actions

GitHub Actions is free to use for this work. Public repositories get unlimited free minutes on standard GitHub-hosted runners. Private repositories on the GitHub Free plan include 2,000 Linux minutes per month, and no credit card is required. Everything runs on GitHub's machines, so you do not need Docker, databases, or a local development setup.

Keep your practice repository public so you use the unlimited tier and do not hit the private minutes limit. Runner minutes are also billed with multipliers depending on the operating system: Linux is the base 1x, Windows is 2x, and macOS is higher. Stay on `ubuntu-latest` for these exercises. If you later push to a shared organization repository, check billing and policy with the organization admin first.

### GitHub Actions

GitHub Actions has a four-level hierarchy. A workflow is the whole recipe, stored as a YAML file in `.github/workflows/`. An event or trigger is what starts the robot, such as `on: push` or `on: pull_request`. A job is a fresh virtual machine, specified with `runs-on: ubuntu-latest`. Jobs run in parallel unless you declare dependencies with `needs`. A step is one command or action the robot runs in order inside a job.

A few related terms appear constantly. A runner is the virtual machine GitHub spins up to execute a job, and it is clean and disposable on every run. An action is a reusable unit to pull in with `uses:`; for example, `actions/checkout@v4` clones your repository into the runner. The `run` key executes a shell command in the runner. `needs` declares that a job must wait for another job to succeed. `if` adds a condition to a job or step, such as deploying only from `main`. Secrets are encrypted values from repository settings, referenced as `${{ secrets.NAME }}`, and credentials should never be hardcoded in YAML. A matrix runs one job across multiple versions, such as Python 3.11 and 3.12, and is worth exploring after the basics.

A minimal workflow shows the hierarchy clearly:

```yaml
name: CI

on:
  push:
    branches: [main, master]
  pull_request:
    branches: [main, master]
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: echo "put real commands here"
```

In this skeleton, `name` is the label shown in GitHub, `on` is the trigger, `jobs` holds the machines, and `steps` holds the commands. The `push` and `pull_request` triggers cover both common default branch names, `main` and `master`, and `workflow_dispatch` adds a manual "Run workflow" button in the Actions tab. The YAML rules to remember are simple. Indentation uses two spaces and tabs are not allowed. `jobs:` is a map of job IDs, and `steps:` is a list. Each step has `uses:` or `run:`, not both. The workflow file must be inside `.github/workflows/` and end in `.yml` or `.yaml`. GitHub validates the syntax and reports errors in the Actions tab before any job runs.

### First Pipeline

The repo contains both `django-starter` for Django and `mern-starter` for MERN. Both starters already contain a minimal app, a working test, and every file the workflow below expects.

The Django starter contains `manage.py`, the `config/` project package, the `demo/` app, and `requirements.txt`. The `demo` app exposes a health endpoint at `/api/health/`, and `demo/tests.py` contains one test that checks the endpoint returns `{"status": "ok", "app": "django-starter"}`. The MERN starter contains `package.json`, `package-lock.json`, `vite.config.js`, `src/App.jsx`, `src/App.test.jsx`, and `src/setupTests.js`. It uses Vite with React and Vitest with Testing Library.

Create a new public repository on GitHub, for example `ci-demo`, and push the contents of your track's starter into it. You can upload the files through the GitHub web interface, or from the starter folder run the usual sequence: `git init`, `git add .`, `git commit -m "starter"`, `git branch -M main`, `git remote add origin <your repo URL>`, and `git push -u origin main`. If your repository was created with `master` as its default branch, either keep using `master` or rename the default branch in Settings, then General, then Default branch. The workflow below works with both `main` and `master`. Make sure the project root is the repository root, so `manage.py` sits at the top level for Django and `package.json` sits at the top level for MERN. Keep the repository public so it uses the free tier.

To add the workflow, open your repository on GitHub, click "Add file" then "Create new file", and type the path `.github/workflows/ci.yml`. GitHub creates the folders as you type the path. Paste the YAML for your track and commit directly to your default branch for the first run, so you can watch the pipeline execute. You can also create and commit the file locally and push it.

#### Django Workflow

```yaml
name: CI

on:
  push:
    branches: [main, master]
  pull_request:
    branches: [main, master]
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Check out code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'
          cache: 'pip'

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Django system check
        run: python manage.py check

      - name: Run tests
        run: python manage.py test

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.event_name == 'push' && (github.ref == 'refs/heads/main' || github.ref == 'refs/heads/master')
    steps:
      - name: Deploy placeholder
        run: echo "Deploying to production..."
```

The `actions/checkout@v4` step clones your repository into the runner, and without it the virtual machine is empty. The `setup-python` step installs the selected Python version, and `cache: 'pip'` caches dependencies to speed up later runs. `manage.py check` runs Django's system check against the starter's configuration. `manage.py test` runs the single test in `demo/tests.py` against a throwaway test database. The starter uses SQLite, so there is no database service to configure. The test command exits non-zero when the assertion fails, which is what turns the pipeline red.

The deploy job illustrates two ideas. `needs: test` makes it wait for the test job, so if tests fail, deploy never runs. The `if:` condition limits deploy to direct pushes on `main` or `master`, not pull requests. This mirrors real behavior: pull requests are verified, and only the default production branch ships. If your default branch has a different name, replace `main` and `master` in both `branches:` and the `if:` condition with that name.

A few Django issues are common. If `manage.py` is not found, the project is not at the repository root, for example because the starter folder was copied one level down. Push or copy the contents of `django-starter`, not the folder itself, so `manage.py` sits at the top level. If you later move the project into a `backend/` subfolder, add `working-directory: ./backend` to the steps that need it. Also remember that `python manage.py test` exits successfully even if zero tests ran, and the starter already includes one real test in `demo/tests.py`.

#### MERN Workflow

```yaml
name: CI

on:
  push:
    branches: [main, master]
  pull_request:
    branches: [main, master]
  workflow_dispatch:

jobs:
  build-and-test:
    runs-on: ubuntu-latest
    env:
      CI: true
    steps:
      - name: Check out code
        uses: actions/checkout@v4

      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '22'
          cache: 'npm'

      - name: Install dependencies
        run: npm ci

      - name: Build
        run: npm run build

      - name: Run tests
        run: npm test

  deploy:
    needs: build-and-test
    runs-on: ubuntu-latest
    if: github.event_name == 'push' && (github.ref == 'refs/heads/main' || github.ref == 'refs/heads/master')
    steps:
      - name: Deploy placeholder
        run: echo "Deploying to production..."
```

The `npm ci` step installs exactly what is in the starter's `package-lock.json` and fails if the lockfile is missing or out of sync. `npm run build` runs `vite build` and proves the app compiles for production into `dist/`. The `npm test` step runs the starter's `test` script, which is `vitest run`, and it executes the test in `src/App.test.jsx` once and exits automatically. Setting `env: CI: true` tells most tooling to run non-interactively. The `needs` and `if` logic is identical to the Django workflow.

Common MERN issues with this starter include a missing `package-lock.json`, for example if the file is left out when uploading, in which case run `npm install` locally and commit the lockfile. Node must be 22.12 or newer because Vitest and jsdom require it, which is why the workflow uses Node 22. If tests fail, the failing assertion is in `src/App.test.jsx` and the component it tests is `src/App.jsx`. If the test job hangs, someone changed the `test` script to watch mode, so restore `vitest run` or pass `--run`. Both `App.jsx` and `App.test.jsx` live in `src/`, so the workflow does not need a working directory override.

#### The Deploy Job

In both starters the deploy job has the `needs` key set to the test job, `test` for Django and `build-and-test` for MERN. It runs only when the test job succeeds, prints `Deploying to production...`, and proves that job dependencies work. When the test job fails, the deploy job shows as skipped in the job graph, which is the point of the exercise.

The `if:` condition on the deploy job also checks the branch name: `github.ref == 'refs/heads/main' || github.ref == 'refs/heads/master'`. A repository can use either name as its default branch, so both are accepted. If your default branch is something else, add that branch name in three places: the `push.branches` list, the `pull_request.branches` list, and the deploy job's `if:` condition. On a pull request, deploy is skipped by design even when tests pass. On a push to a feature branch, deploy is also skipped, and it runs only after the change reaches the default branch.

You can replace the mock with a real free-tier Render deployment using a deploy hook and a GitHub Actions secret. See [deploy_hook.md](./deploy_hook.md) for the full walkthrough covering the Django and MERN starters, Render service setup, creating the hook, storing it as `DEPLOY_HOOK_URL`, and updating the deploy job to call it with `curl -X POST "${{ secrets.DEPLOY_HOOK_URL }}"`. Keep this as a follow-up exercise, and never use a production hook in a public practice repository. A deploy hook is a credential, so it belongs in repository secrets and never in YAML.

### Reading the Actions UI

Open the Actions tab to watch your pipeline. The left side lists workflow runs, each with a status icon. Clicking a run shows the job graph, with the test job (`test` for Django, `build-and-test` for MERN) and `deploy` as boxes connected by an arrow. Clicking a job shows its live log with timestamps, and the deploy job appears skipped with a tooltip when tests fail. If no run has started yet, select the CI workflow in the left sidebar and click the "Run workflow" button, which appears because the workflow includes `workflow_dispatch`.

When something fails, read the logs bottom-up. The last error line is usually the cause, and the lines above it give context.

### Intentional Failing

Run these commands from the repository root. The examples assume your default branch is `master`. If your repository uses `main`, replace `master` with `main`. The `gh` commands require the GitHub CLI. If you do not have it, run `gh auth login` once, or do the same steps on GitHub in the browser.

**1. Create a branch and open a Pull Request**

Start on your default branch and create a short-lived branch:

```bash
git switch master
git pull
git switch -c feature/break-it
```

You will push the branch before opening the pull request in step 3.

**2. Introduce a deliberate failure**

For Django, change the health view so the test in `demo/tests.py` fails:

```bash
sed -i "s/'status': 'ok'/'status': 'down'/" demo/views.py
git diff
```

For MERN, change the count assertion in `src/App.test.jsx` so it expects the wrong value:

```bash
sed -i 's#/click count: 1/i#/click count: 2/i#' src/App.test.jsx
git diff
```

On macOS, use `sed -i ''` instead of `sed -i`.

**3. Push and watch the checks fail**

Commit and push the broken change to `feature/break-it`. Use `demo/views.py` for Django or `src/App.test.jsx` for MERN:

```bash
git add demo/views.py
git commit -m "Break health check on purpose"
git push -u origin feature/break-it
```

Open the pull request with the GitHub CLI:

```bash
gh pr create --base master --head feature/break-it --title "Break it on purpose" --body "Deliberate failing change to test CI."
```

If you use `main`, set `--base main`. Without the GitHub CLI, open the repository on GitHub and click "Compare & pull request" for the pushed branch.

Watch the status checks and open the pull request in your browser:

```bash
gh pr checks --watch
gh pr view --web
```

The pull request checks should turn **red**.

**4. Verify the bouncer (Branch Protection)**

Check the merge state:

```bash
gh pr checks
gh pr view --json mergeStateStatus
```

If branch protection with required status checks is active, merging is blocked. You can verify this in the browser by opening the pull request; the merge button is disabled.

If branch protection is not enabled yet, open the repository in the browser, go to **Settings**, then **Branches**, and add a branch protection rule for `master` or `main`. Enable **Require status checks to pass before merging** and select **`test`** (Django) or **`build-and-test`** (MERN). Run `gh pr view --json mergeStateStatus` again after the rule is saved.

Notice that the **deploy** job never ran because its `needs` dependency (`needs: test` or `needs: build-and-test`) failed. Confirm this in the Actions run for the pull request.

**5. Fix, push, and ship**

Undo the deliberate error and commit the fix.

For Django:

```bash
sed -i "s/'status': 'down'/'status': 'ok'/" demo/views.py
git add demo/views.py
git commit -m "Restore health check"
git push
```

For MERN:

```bash
sed -i 's#/click count: 2/i#/click count: 1/i#' src/App.test.jsx
git add src/App.test.jsx
git commit -m "Restore count assertion"
git push
```

Watch the pull request checks turn **green**, then merge into your default branch:

```bash
gh pr checks --watch
gh pr merge --squash --delete-branch
```

If branch protection requires a review, merge through the GitHub browser UI after approval. If you use the browser to merge, the branch is deleted on GitHub and you can run `git switch master` and `git pull` locally.

After the merge, the push to the default branch triggers the pipeline again, and the **deploy** job runs automatically. Watch the new run from the command line:

```bash
git switch master
git pull
gh run list --workflow ci.yml --limit 3
```

Open the latest run in the Actions tab to confirm the test job passed and the deploy job ran.

Nobody logged into a server manually, nobody missed a dependency, and the exact commit that broke the build stayed isolated and visible the entire time, the same small-change, auto-checked loop large engineering teams rely on at scale.

### Add a Status Badge to Your README

Add this line near the top of your repository's `README.md`, replacing `USERNAME` and `REPO` with your GitHub username and repository name:

```markdown
![CI](https://github.com/USERNAME/REPO/actions/workflows/ci.yml/badge.svg)
```

After a successful run, the badge shows green at the top of your repository. A recruiter can click it and see real check history, which makes the project stand out in a portfolio.

## Troubleshooting Common Failures

If pushing `ci.yml` produces no run at all in the Actions tab, first check the repository's default branch. A workflow whose trigger only lists `main` will not start on a repository that uses `master`, which is why both workflow triggers above include `main` and `master`. Confirm the file is at `.github/workflows/ci.yml` at the repository root and not nested inside a starter subfolder. Confirm Actions is enabled under Settings, then Actions, then General, with "Allow all actions and reusable workflows" selected. You can also open the Actions tab, select the CI workflow, and click "Run workflow" manually.

If the pipeline turns red before any job starts, the YAML has a syntax problem. Check indentation, make sure you used spaces and not tabs, and confirm the file is inside `.github/workflows/`. The Actions tab shows the validation message.

If `manage.py` is not found in the Django starter, `manage.py` is not at the repository root, so confirm the contents of `django-starter` were pushed and not the folder itself. If `npm ci` fails in the MERN starter, `package-lock.json` is missing or out of date, so run `npm install` locally and commit the lockfile. If the MERN job fails immediately on Node, confirm the workflow uses Node 22 or newer, since Vitest and jsdom require 22.12 or newer. If the test job hangs, the `test` script was changed to watch mode, so restore `vitest run` in the MERN starter or rerun `manage.py test` in the Django starter. If deploy is skipped on a push where you expected it to run, confirm the push went to the repository's default branch, `main` or `master`, and that the deploy job's `if:` condition includes that branch name. If deploy runs on a pull request, the `if:` condition is missing or placed on a step instead of the job. If deploy runs after a failing test, check the spelling of the job ID in `needs`, which is `test` for Django and `build-and-test` for MERN. If the pipeline is green but no tests ran, confirm `demo/tests.py` or `src/App.test.jsx` still contains a real test. If Django tests hit a database connection error, the starter settings were changed away from the included SQLite database.

## Going Further

Once the basic pipeline works, good next steps are adding a matrix so tests run on Python 3.12 and 3.13 for Django or Node 22 and 24 for MERN, adding a lint step before tests, caching dependencies explicitly and comparing run times, and adding a scheduled workflow that runs tests nightly. You can also wire a real Render deploy hook using a repository secret in a throwaway project by following [deploy_hook.md](./deploy_hook.md), require both a review and a status check on the default branch to demonstrate a blocked merge, or add a second workflow with a different trigger such as release tags.

