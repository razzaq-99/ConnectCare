# ConnectCare Lite · Team starter

**Find your name below, open your files and search for `TODO(Your Name)`.** Each assigned file identifies one owner, a feature branch, a development agent and the command for that person's tests. The source files contain the task instructions. This repository contains no answer key.

[Your files and tasks](TEAM.md) · [Clone, push and review](CONTRIBUTING.md) · [Test scenarios](TESTING.md) · [Microsoft Foundry setup](AZURE.md)

| Member | Responsibility | Branch | Command ID |
| --- | --- | --- | --- |
| [Abdul Razzaq](TEAM.md#abdul) | Foundry orchestration, citations and cancellations | `feature/agent-sdk` | `abdul` |
| [Shahbaz](TEAM.md#shahbaz) | Native MCP, applications and scheduling | `feature/custom-mcp` | `shahbaz` |
| [Hamza](TEAM.md#hamza) | Foundry IQ and document verification status | `feature/foundry-iq` | `hamza` |
| [Rizwan](TEAM.md#rizwan) | Azure AI Search hybrid retrieval and rescheduling | `feature/rag-search` | `rizwan` |
| [Dastageer](TEAM.md#dastageer) | Coverage OpenAPI contract and application status | `feature/openapi` | `dastageer` |
| [Quratulain](TEAM.md#quratulain) | Custom functions, recommendations and package catalog | `feature/function-tools` | `quratulain` |
| [Bashkan](TEAM.md#bashkan) | Geoapify, optional catalog tools and slot discovery | `feature/geoapify` | `bashkan` |
| [Iftikhar](TEAM.md#iftikhar) | Customer context, session UI and agent evaluation | `feature/auth-ui-evaluation` | `iftikhar` |

## Run on Windows

Use Python 3.12, Git and PowerShell. After cloning the team repository, open a terminal in the folder containing `start.ps1`. Choose one first-run command.

| First run | Command |
| --- | --- |
| Local PostgreSQL on port 5432 with the postgres user | `.\start.ps1` |
| SQLite trial without a PostgreSQL installation | `.\start.ps1 -Quick` |

The script installs development dependencies, generates a private `.env` with two independent signing keys, initializes the 12 tables and starts FastAPI and Streamlit. The default database is `connectcare_starter`. Quick mode creates `connectcare_starter.db`. An existing `.env` or environment variables take precedence. Use a fresh clone with your own settings. Do not reuse another project's database or keys.

Open [ConnectCare](http://127.0.0.1:8501). Create an account with a fictional email, 15–128 character passphrase, synthetic phone number and a test address in Gulberg III. Registration signs you in. Try **Check coverage**, **Compare plans**, **My Connection**, and **My Profile**. Refresh and verify that you remain signed in. Log out through **My Profile**. If you want a scheduled visit, follow [the returning customer instructions](TESTING.md#sample-customers).

Run these in a second PowerShell window. Substitute your command ID for `hamza`.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m scripts.team show hamza
& $py -m pytest -q
& $py -m scripts.team test hamza
```

**The shared baseline should pass. Your assignment tests should initially fail.** Use the failed assertions as your implementation checklist. Replace `raise Pending(...)` in your own functions. Keep the owner header, add one new test and rerun your checks. No Azure credentials are needed for the tests. Stop the app with Ctrl+C and restart after edits using `& $py run.py`.

### Manual setup if PowerShell scripts are restricted

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-dev.txt
& $py -m scripts.setup --quick
& $py run.py
```

Replace `--quick` with `--create-db` on a fresh PostgreSQL setup. For an existing configured database, use `-m scripts.setup` without flags. Linux and macOS use `python3.12 -m venv .venv` and `.venv/bin/python`.

## What works immediately

- Streamlit login and registration, JWT session restoration, logout, the AI Assistant homepage, My Connection and My Profile.
- FastAPI, database models, test records, user ownership, profile edits, price previews, human review checks and all nine authenticated MCP tool signatures.
- Local chat examples include “Check coverage in Gulberg III”, “Do I need building permission?” and “What delayed similar apartment installations?”. These use test inventory, policy files and local keyword search.
- The SDK can render a development agent definition offline with `python -m scripts.publish_agent` after setup. Live cloud calls require separate configuration.

## What the team builds

The nine tools have real input schemas and a shared transport. Their assigned business functions are incomplete. Requests that reach a placeholder report “awaiting implementation” and protected actions return HTTP 501. The SDK also needs the team's IQ, hybrid retrieval, OpenAPI, native MCP, catalog, external lookup and evidence work. Local chat can depend on several members' tools. Use `python -m scripts.probe hamza` against the running API to try one assigned MCP tool directly.

## Layout

| Directory | Contents |
| --- | --- |
| `cc/accounts`, `cc/customers`, `cc/home` | Authentication, customer data, public agent context and UI summaries |
| `cc/assistant` | Foundry SDK, local assistant, function registry, MCP and reviews |
| `cc/knowledge`, `knowledge` | IQ, historical retrieval, eight synthetic policies and 60 sample cases |
| `cc/coverage`, `cc/packages` | Coverage API, Geoapify, quotes and package recommendations |
| `cc/applications`, `cc/installations` | Application, document, availability and visit handlers |
| `frontend/component` | Existing responsive interface, original artwork and browser session bridge |
| `scripts`, `tests`, `.github` | Setup, team commands, tests, pull request template and CI |

This is a private training project. Use synthetic data. The app does not verify email ownership, process payments, send messages or dispatch technicians. A page reload starts a fresh chat view while preserving a valid sign-in.
