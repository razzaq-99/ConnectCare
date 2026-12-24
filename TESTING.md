# Testing the starter

## Three test levels

From the repository root in PowerShell, use `$py = ".\.venv\Scripts\python.exe"`. The tests start a disposable FastAPI server on a random local port, reset a separate database for each test and use SDK mocks. They require no Azure sign-in or personal credentials.

| Command | Purpose | On a fresh clone |
| --- | --- | --- |
| `& $py -m pytest -q` | Shared baseline, auth, UI, ownership, safe failure and agent schemas | 19 checks should pass |
| `& $py -m scripts.team test hamza` | One person's test file, using the real MCP server where applicable | Fails until that assignment works |
| `& $py -m scripts.team test all` | Baseline, all eight member files and integrated scenarios | Expected to fail until integration |

The original team starter contains 21 member tests and 20 integration tests alongside the baseline. Test counts grow as you add coverage. To run one test, use `& $py -m pytest tests/members/test_hamza.py::test_iq_retrieval_only -q`. Add a test for an uncovered failure case. Keep assertions and ownership headers intact.

By default, tests use disposable SQLite. To test PostgreSQL, set the shell variable `CC_TEST_PG_URL` to a `postgresql+psycopg` URL for a dedicated test database. A random schema is created and removed. The role needs permission to create schemas. No personal `DATABASE_URL` is used by pytest.

## Sample customers

The UI requires a login. Use only fictional data. **Create account** gives you a fresh customer without applications. For a scheduled visit run the following once after setup.

```powershell
& $py -m scripts.demo_account returning
```

Choose a test password and use the email printed by the command. The seeded CC-2048 user has application CC-1086 and booking B-1086. Use `new` in place of `returning` to enable CC-2049 without an application. The command preserves existing passwords. Sign out before switching accounts. Keep one browser hostname, such as 127.0.0.1, because cookies follow that hostname.

## Try one MCP tool directly

Start the application and run `& $py -m scripts.probe hamza` in a second window. Use the ConnectCare test login for that local database. The probe calls `/me` to build example arguments and `/tools` to invoke your handler. It bypasses the chat workflow, so a pending customer context or IQ feature cannot block another member's tool. It uses real local test data. If a write produces a review, the probe declines it automatically and signs its own session out. A 501 response identifies an unfinished task.

| Command ID | Account | Tool |
| --- | --- | --- |
| abdul | Returning, scheduled | cancel_installation |
| shahbaz | Fresh, Gulberg III | create_connection_application |
| shahbaz --tool schedule_installation | Approved without a visit | schedule_installation |
| hamza | Returning | get_document_checklist |
| rizwan | Returning | reschedule_installation |
| dastageer | Returning | get_application_status |
| quratulain | Either | list_internet_packages |
| bashkan | Returning | get_available_slots |
| iftikhar | Either | get_customer_details |

After the application handler is implemented, submit through **Compare plans → Fiber Plus → Review application → Submit application**. Copy the application reference from My Connection and customer ID from My Profile. The local operator can then simulate document verification. Replace both placeholders.

```powershell
& $py -m scripts.operator verify CC-YOURREFERENCE --owner CC-YOURCUSTOMER
```

Reload, then test scheduling. Once scheduling is implemented and a booking confirmed through the app, use `activate` instead of `verify` to simulate service activation. These commands modify the local sample records and are never agent tools.

## Integration checks after the team finishes

| Scenario | How to verify |
| --- | --- |
| Registration | Use a new email. Submit both steps and confirm that My Connection starts with no application. Duplicate emails should be rejected. |
| Refresh and restart | Record the customer ID in My Profile. Refresh and reopen the same URL in the same browser. Restart both processes using the same database and key. Confirm the customer ID is unchanged. |
| Sign out | Open a second tab. Choose My Profile → Log out in the first tab. Both tabs should return to sign-in. Reload and verify the previous profile stays hidden. |
| Separate devices | Sign in with two different accounts in separate browser profiles. Each should see its own details and applications. |
| Sign-in email | Edit the contact email, log out, and sign back in with the original email. The new contact address should still be visible. |
| Coverage | Gulberg III starts with 12 free ports. Cantt has none. Jail Road requires a survey. Unknown locations cannot establish availability. |
| Plan quote | For two simultaneous work calls and two streams the estimate is 70 Mbps. P75 costs 4,800 + 5,000 + 3,000 − 2,000 = PKR 10,800 initially. |
| Policy and history | Ask for building permission and a historical exception. Current CC-P02 §1 requires written approval. CASE-010 is a superseded example. |
| Documents | Submit an application as a new customer. Verify scheduling is blocked until the operator verifies the documents. |
| Ownership | The second customer cannot read CC-1086 or accept a review created by the first customer. |
| Approval | Ask to cancel. A typed yes leaves the booking intact. Review the change and select the explicit confirmation button. |
| Concurrency | Two competing approvals for the last port and slot should yield one success and one conflict. Cancelling twice should release one port. |
| Profile | Change a notification setting, reload and verify persistence. Coverage lookup does not update the registered address. |
| Cloud tools | Confirm that IQ policy citations come from the active document, historical results have case IDs, and the native trace includes an OpenAPI call for coverage. |
| Catalog | Check compatibility in the selected project. No message may be sent from this pilot. |

## Inspect PostgreSQL

Use read-only SQL in pgAdmin to compare the UI and the application records before and after confirmation.

```sql
SELECT ca.owner, COUNT(ls.id) AS live_sessions
FROM customer_accounts ca
LEFT JOIN login_sessions ls ON ls.owner = ca.owner AND ls.expires > EXTRACT(EPOCH FROM NOW())
GROUP BY ca.owner;

SELECT a.id, a.state, a.version, a.quote->>'initial_pkr' AS initial_pkr,
       b.id AS booking, b.state AS visit_status, s.start AS start_pkt
FROM applications a
LEFT JOIN appointments b ON b.app_id = a.id
LEFT JOIN installation_slots s ON s.id = b.slot_id
ORDER BY a.id, b.id;

SELECT name, ports, survey FROM service_areas ORDER BY name;
SELECT trace, operation, status, result->>'booking_id' AS booking
FROM agent_actions ORDER BY expires DESC LIMIT 10;
SELECT id, owner, mode, json_array_length(messages) AS turns FROM conversations;
```

The project retains synthetic activity for review. Archived data can outlive a browser session. Use a fresh database for a clean demonstration. The operator commands directly change test fixtures and must stay outside customer-facing routes.
