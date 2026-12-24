# GitHub workflow

## Abdul Razzaq · first push

Create an empty private GitHub repository. Extract the starter and open the directory containing `README.md`. Keep the completed backup separate. Use the repository URL GitHub provides in place of the example.

```powershell
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "Start ConnectCare Lite team project"
git remote add origin https://github.com/YOUR-ORG/connectcare-lite.git
git push -u origin main
git switch -c develop
git push -u origin develop
```

Before committing, verify that the staged files contain only the starter, including `.github`, `.streamlit` and `.env.example`. Exclude databases, virtual environments, credentials and ZIPs. Invite each member to the repository with permission to push feature branches. Where available, require pull requests and passing checks on `develop` and `main`. Keep final merge decisions with Abdul. The repository does not configure GitHub accounts, permissions or branch protection.

## Team members · example for Hamza

Clone the repository once. Replace the URL, command ID, branch and file paths with your [assigned values](TEAM.md).

```powershell
git clone https://github.com/YOUR-ORG/connectcare-lite.git
cd connectcare-lite
git switch -c feature/foundry-iq origin/develop
py -3.12 -m scripts.team show hamza
.\start.ps1 -Quick
```

Open your files in your editor. Search for `TODO(Hamza)`. Use a second terminal in the repository root to test while the app stays open. The member test command runs just your test file.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m scripts.team test hamza
& $py -m pytest -q
& $py -m ruff check .
git status --short
git add cc/knowledge/iq.py cc/applications/documents.py tests/members/test_hamza.py
git diff --cached
git commit -m "Implement policy retrieval and document checklist"
git push -u origin feature/foundry-iq
```

Open a pull request from your branch into **develop** and request Abdul's review. Use the included template. Commit additional fixes to the same branch and run `git push`. If your local branch already exists, switch to it with `git switch feature/foundry-iq`.

## Review and merge

1. Check the diff and the member's evidence. Look for changes to another member's file, weakened tests, shared secrets or unreviewed side effects.
2. With GitHub Actions enabled, the workflow runs lint and the shared baseline on pull requests. For `develop` it compares changed files against [the assignment list](scripts/team.py) and runs the tests of affected owners. It relies on no Azure secrets. A shared-only change triggers the baseline, so reviewers should run relevant member tests separately.
3. Merge each reviewed pull request into `develop`. Before a new task, start a fresh branch from the latest `origin/develop`. Keep Azure portal experiments reproducible in the SDK code.
4. Once all work is integrated, run `python -m scripts.team test all`. Open the final pull request from `develop` to `main`. The full suite runs on that pull request. Manual workflow dispatch runs baseline and lint only.
5. Test the combined definition with the lead's development agent. The supplied publisher only creates individual development versions. Merging Git commits never changes the shared Azure agent.

## Rules that keep branches independent

- The ownership labels are ordinary source comments, visible in GitHub and in every clone. They carry no access privileges.
- Add code and tests in your assigned files. Coordinate any new dependency, public signature or database migration with the lead. Update the assignment list if new files need owner-specific CI.
- Keep the HTTP MCP schemas, identity checks, customer isolation, transaction boundaries and review checks intact. Use a separate local database per member. Only the approval route may authorize a business change.
- Use fictional customers. Never push `.env`, live keys, account cookies, database exports, private screenshots or raw cloud traces.
