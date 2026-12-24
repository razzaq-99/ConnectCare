# Work assignments

Follow the links to your own files. The comments above the functions explain required behavior, test fixtures and return values. Shared files identify a reviewer. The nine tool signatures live in [mcp_server.py](cc/assistant/mcp_server.py) and point to their individual handlers. You can work without editing that shared registry.

<a id="abdul"></a>

## Abdul Razzaq

Foundry orchestration, citations and cancellations. Start with a simulated Responses message and a case search result. Check label ordering and duplicate removal. Verify that a rejected or replayed cancellation never frees an extra port. Review final schema changes across teams.

- **Branch** `feature/agent-sdk`
- **Agent** `cc-abdul-dev`
- **MCP** `cancel_installation`
- **Edit** [cc/assistant/foundry.py](cc/assistant/foundry.py) · [cc/assistant/agent.py](cc/assistant/agent.py) · [cc/installations/cancel.py](cc/installations/cancel.py)
- **Test file** [test_abdul.py](tests/members/test_abdul.py)
- **Run** `python -m scripts.team test abdul`

<a id="shahbaz"></a>

## Shahbaz

Native MCP, applications and scheduling. Build the native MCP tool without making network calls. The laptop uses bridge mode. Use a fresh account for an application, then verify the three documents with the operator command and preview a visit. Keep commit authorization in the existing approvals layer.

- **Branch** `feature/custom-mcp`
- **Agent** `cc-shahbaz-dev`
- **MCP** `create_connection_application`, `schedule_installation`
- **Edit** [cc/assistant/native.py](cc/assistant/native.py) · [cc/applications/create.py](cc/applications/create.py) · [cc/installations/schedule.py](cc/installations/schedule.py)
- **Test file** [test_shahbaz.py](tests/members/test_shahbaz.py)
- **Run** `python -m scripts.team test shahbaz`

<a id="hamza"></a>

## Hamza

Foundry IQ and document verification status. Start with the offline SDK objects and a missing document row. Only set IQ_CONNECTION after policy_tool works. Verify that one official policy supplies a citation. Never treat a historical case as a current policy.

- **Branch** `feature/foundry-iq`
- **Agent** `cc-hamza-dev`
- **MCP** `get_document_checklist`
- **Edit** [cc/knowledge/iq.py](cc/knowledge/iq.py) · [cc/applications/documents.py](cc/applications/documents.py)
- **Test file** [test_hamza.py](tests/members/test_hamza.py)
- **Run** `python -m scripts.team test hamza`

<a id="rizwan"></a>

## Rizwan

Azure AI Search hybrid retrieval and rescheduling. Use the fake Search client first. Verify that text-only queries skip the embedding deployment. Test the scheduled visit on CC-2048 and move it to a free slot without consuming another port. Add a conflict test.

- **Branch** `feature/rag-search`
- **Agent** `cc-rizwan-dev`
- **MCP** `reschedule_installation`
- **Edit** [cc/knowledge/retrieval.py](cc/knowledge/retrieval.py) · [cc/installations/move.py](cc/installations/move.py)
- **Test file** [test_rizwan.py](tests/members/test_rizwan.py)
- **Run** `python -m scripts.team test rizwan`

<a id="dastageer"></a>

## Dastageer

Coverage OpenAPI contract and application status. Start by comparing the specification with the JSON returned by the existing coverage API. Check zero ports in Cantt and a survey on Jail Road. The native tool registration can wait for Shahbaz. Direct schema and status tests run now.

- **Branch** `feature/openapi`
- **Agent** `cc-dastageer-dev`
- **MCP** `get_application_status`
- **Edit** [cc/coverage/openapi.py](cc/coverage/openapi.py) · [cc/applications/progress.py](cc/applications/progress.py)
- **Test file** [test_dastageer.py](tests/members/test_dastageer.py)
- **Run** `python -m scripts.team test dastageer`

<a id="quratulain"></a>

## Quratulain

Custom functions, recommendations and package catalog. Start with the bandwidth function and price helper. Use two work calls, two streams and a PKR 5,000 budget. Check the monthly price separately from the installation total. Keep the quote function available to setup and the UI.

- **Branch** `feature/function-tools`
- **Agent** `cc-quratulain-dev`
- **MCP** `list_internet_packages`
- **Edit** [cc/packages/service.py](cc/packages/service.py)
- **Test file** [test_quratulain.py](tests/members/test_quratulain.py)
- **Run** `python -m scripts.team test quratulain`

<a id="bashkan"></a>

## Bashkan

Geoapify, optional catalog tools and slot discovery. Use the mocked MCP transport and catalog flags first. Check slot time zones, unavailable slots and date validation. For a live Geoapify test send a synthetic public area only. Leave external catalog writes disabled.

- **Branch** `feature/geoapify`
- **Agent** `cc-bashkan-dev`
- **MCP** `get_available_slots`
- **Edit** [cc/coverage/geoapify.py](cc/coverage/geoapify.py) · [cc/assistant/catalog.py](cc/assistant/catalog.py) · [cc/installations/availability.py](cc/installations/availability.py)
- **Test file** [test_bashkan.py](tests/members/test_bashkan.py)
- **Run** `python -m scripts.team test bashkan`

<a id="iftikhar"></a>

## Iftikhar

Customer context, session UI and agent evaluation. The existing authentication and screens are shared infrastructure. Build the small public customer context, guard repeated logout clicks, and score tool evidence without recording any private fields. Demonstrate a failed logout retry and a second tab signing out.

- **Branch** `feature/auth-ui-evaluation`
- **Agent** `cc-iftikhar-dev`
- **MCP** `get_customer_details`
- **Edit** [cc/customers/context.py](cc/customers/context.py) · [scripts/evaluate_assistant.py](scripts/evaluate_assistant.py) · [frontend/component/bridge.mjs](frontend/component/bridge.mjs)
- **Test file** [test_iftikhar.py](tests/members/test_iftikhar.py)
- **Run** `python -m scripts.team test iftikhar`

## How to finish a task

Keep the existing function names and parameter shapes. Remove each placeholder once its implementation is ready. Add an edge case to your test file. Run your assigned checks, then run the baseline. In the pull request include a synthetic example, test results and any cloud integration still awaiting another member.

Use the account in your own development project or the personal agent assigned above in the shared project. The names are a team convention. File comments and agent names do not enforce access permissions.
