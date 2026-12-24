# Microsoft Foundry for the ConnectCare team

## First agent on your own branch

1. Use [TEAM.md](TEAM.md) to find your development agent name and command ID. Each member signs in with their own Azure identity. Access to the shared development project and deployment must already be granted. Portal edits and Git commits are separate. Capture lasting changes in your assigned source files.
2. Start with the local app and run `python -m scripts.publish_agent` after setup. It prints a definition without network calls. An empty model is labeled preview-only.
3. For a live bridge test, set only FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL and your personal FOUNDRY_AGENT in your generated .env. Keep TOOL_TRANSPORT=bridge. Leave IQ_CONNECTION, Geoapify and catalog settings empty while those modules are pending. Run `az login` and check `az account show`.
4. For example, Hamza sets `FOUNDRY_AGENT=cc-hamza-dev` and runs `python -m scripts.publish_agent --member hamza --publish`. Substitute your own ID and agent. This creates a development version through the Azure SDK. The helper rejects shared agent names and mismatched member IDs. This local guard does not change Azure permissions.
5. Set `AGENT_MODE=foundry`, restart both services with `python run.py` and ask “Use checkCoverage for Gulberg III, Lahore. How many ports are available?” Inspect Activity for the actual tool call. Running the app supplies the bridge callbacks and signed customer context. Tool schemas can be present while their handlers still respond with an unfinished message.

The remaining sections describe the integrated system. Enable IQ after Hamza's changes, cloud case retrieval after Rizwan's changes, and native mode after Shahbaz and Dastageer finish their handlers. Use the personal development agent while testing. Index updates write shared resources. Coordinate those with the lead and use synthetic data only.


The same Streamlit and FastAPI code supports a laptop and an Azure-hosted API. Start with **bridge** for development. Use **native** to demonstrate direct Foundry MCP and OpenAPI access. Configuration changes require a restart. Recreate the agent version after changing the model, tool mode, tool connections, or tool schemas. All resource names and identifiers below are examples.

## 1. Sign in and select resources

First run local setup from README.md to create .env and the test records. In the same PowerShell window, define the Python path and sign in to your development account using Azure CLI.

```powershell
$python = ".\.venv\Scripts\python.exe"
az login
az account show
```

Use the **project endpoint** from the Microsoft Foundry project overview. Supply model deployment names. Use a chat model that supports the chosen tools and a separate embedding deployment for case search. Configure these fields in .env. Leave AGENT_MODE=local until the development agent version exists.

```dotenv
FOUNDRY_PROJECT_ENDPOINT=https://YOUR-RESOURCE.services.ai.azure.com/api/projects/YOUR-PROJECT
FOUNDRY_MODEL=YOUR-CHAT-DEPLOYMENT
FOUNDRY_AGENT=cc-hamza-dev
TOOL_TRANSPORT=bridge
SEARCH_ENDPOINT=https://YOUR-SEARCH.search.windows.net
IQ_BASE=connectcare-policies
IQ_CONNECTION=connectcare-iq
AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com
EMBEDDING_DEPLOYMENT=YOUR-EMBEDDING-DEPLOYMENT
STORAGE_ACCOUNT_URL=https://YOUR-STORAGE.blob.core.windows.net
STORAGE_RESOURCE_ID=/subscriptions/YOUR-SUBSCRIPTION/resourceGroups/YOUR-GROUP/providers/Microsoft.Storage/storageAccounts/YOUR-STORAGE
POLICY_CONTAINER=cc-policies
CASE_INDEX=cc-installations-v1
```

Use the Azure development account and managed identities with the permissions needed for each operation. The app uses DefaultAzureCredential. Confirm that the developer can create agent versions and invoke the deployment. Separate setup permissions from runtime permissions. Typical data and resource access for this pilot is listed below. Check effective assignments in your own subscription.

| Identity | Access needed |
| --- | --- |
| Setup operator | Write sample blobs, manage Search definitions, upload index documents and invoke embeddings |
| Search service managed identity | Read the development policy container when using its storage ResourceId |
| IQ project connection identity | Query the Search knowledge base and underlying documents |
| FastAPI runtime | Invoke the project agent and embeddings, read case index data, reach PostgreSQL |
| Project managed identity in native mode | Request a token for the coverage API and match the allowed principal |

Use a separate development storage container and index. The upload script replaces the eight matching sample files, updates the specified knowledge source and knowledge base, and upserts the 60 synthetic case IDs. Azure deployments, storage, searches, embeddings, built-in tools and model calls may incur charges.

## 2. Create the retrieval resources

```powershell
& $python -m scripts.index_knowledge iq --apply
& $python -m scripts.index_knowledge status
& $python -m scripts.index_knowledge cases --apply
```

Wait for ingestion to succeed. Check the Search indexer and permissions if some files fail. You can also use an existing IQ knowledge base by supplying its name and connection and skipping the IQ setup command.

- **Foundry IQ** uses one Azure Blob knowledge source and a knowledge base. Each synthetic document has a policy ID, revision, effective date and section. The agent is instructed to retrieve policy evidence and cite the document and section. If your Azure service requires a different knowledge base API version, set IQ_MCP_VERSION and update the connection together.
- **Case retrieval** uses an unrelated index with text, filterable service area and building metadata, delay and embedding vector. The application calls the Azure OpenAI embeddings endpoint then requests keyword plus vector search, returning at most three case IDs. Keep one embedding deployment for indexing and querying. Changing vector dimensions requires a new index name.

In the Foundry project, connect the IQ knowledge base as a remote MCP connection using an identity with Search query access. Use its actual project connection name as IQ_CONNECTION. The server URL is the following, with your service and API version.

```text
https://YOUR-SEARCH.search.windows.net/knowledgebases/connectcare-policies/mcp?api-version=2026-11-01-preview
```

Only knowledge_base_retrieve is exposed from that connection. This is separate from the nine ISP tools. A public Search endpoint is not required if the managed service can reach the endpoint through your approved network setup.

## 3. Add Geoapify

Create an API key in your Geoapify account. Use one or both integration paths.

- Set GEOAPIFY_API_KEY in .env for **Check coverage → Verify area with Geoapify**. The API sends a service area and Lahore via geocode_address to the official remote MCP server. It uses the x-api-key header. It does not send the street, phone or name. The assistant gets the constrained resolve_service_area adapter when this key is available without a native Geoapify connection.
- To attach Geoapify directly to Foundry, create a remote MCP project connection for `https://api.geoapify.com/v1/mcp` with the service key stored as a custom x-api-key header. Set GEOAPIFY_CONNECTION to its connection name. The agent allows geocode_address, reverse_geocode_coordinates and get_timezone only. Use synthetic test locations. The direct connection is controlled by agent instructions and its tool allowlist. For strict server-side area validation, use the adapter only.

The location service has no ISP port data. The operational check reads service_areas. A failed lookup cannot establish coverage or change the profile address. Check the provider dashboard for applicable usage limits.

## 4. Register and exercise the agent

The example below is for Hamza. Change the member ID and FOUNDRY_AGENT together. First inspect the generated definition locally. The second command creates a version in the configured Foundry project.

```powershell
& $python -m scripts.publish_agent
& $python -m scripts.publish_agent --member hamza --publish
```

Then set AGENT_MODE=foundry, restart the app and ask a question. Creating a version does not deploy a public customer site. In a second terminal with the same Python environment, you can run the following checks.

```powershell
.\.venv\Scripts\python.exe -m scripts.verify
.\.venv\Scripts\python.exe -m scripts.verify --geo
.\.venv\Scripts\python.exe -m scripts.verify --cloud
.\.venv\Scripts\python.exe -m scripts.evaluate_search
```

Each scripts.verify command prompts for the email and password of a registered ConnectCare test customer, then signs out its own session on exit. Use a test account created in the UI. Azure CLI credentials authenticate the SDK separately. The basic check reads the current identity and inventory. It reports a pending customer context until Iftikhar's implementation is merged. The full cloud check requires all relevant handlers. The Geoapify check makes an external lookup. The cloud check sends four synthetic prompts and prints tool evidence, citations and short answers. Verify the results against the policies and PostgreSQL. The evaluation runs ten paired keyword and hybrid searches, scoring top-three hits and median latency using editable synthetic labels.

FastAPI holds the conversation reference and calls the Responses API through AIProjectClient. It passes one agent reference and submits function_call_output records in the same conversation. The loop stops after ten rounds or a timeout. The first three business functions are estimate_bandwidth, recommend_package and calculate_initial_cost. Historical search is a separate function. Activity details show tool names, elapsed time, trace ID and returned token totals when available.

## 5. Switch to direct hosted tools

Bridge mode registers the nine MCP input schemas as SDK functions. FastAPI forwards each call to the actual local MCP server and resolves checkCoverage through the same service as the API. IQ stays remote. This works when Azure cannot connect to localhost.

Native mode registers a managed-identity OpenAPI tool with only GET /coverage/check and a remote MCP tool with all nine names. It requires a reachable HTTPS API and the same PostgreSQL data, identity configuration and signing key for the API and MCP operations.

1. Run `python -m uvicorn cc.api:app --host 0.0.0.0 --port 8000 --no-access-log` in your private Azure development workload behind HTTPS. Initialize its database using setup with a generated .env or equivalent environment variables. Use PostgreSQL with TLS for Azure. Use distinct high-entropy JWT_SECRET and MCP_SECRET values of at least 40 characters each. Keep both in server-side secrets and use the same pair on every API replica. Set COOKIE_SECURE=true when serving the UI over HTTPS. Keep API_URL=http://127.0.0.1:8000 in the colocated API process for its own calls.
2. Allow externally routed access only to the MCP transport and authenticated coverage operation where feasible. Keep customer API routes and developer docs on an access-controlled path. A local Streamlit process may call the hosted API using its own API_URL if the authenticated route is reachable. Start that UI via `python -m streamlit run streamlit_app.py`. Keep this pilot private. Use HTTPS for the browser and API, preserve the public Host and scheme at the trusted reverse proxy, and route /api through the Streamlit gateway. The gateway checks the request origin and rewrites the cookie path. Avoid logging credentials, cookies, signed headers or request bodies.
3. Register a coverage API audience in Entra. Set COVERAGE_AUDIENCE to its application ID URI and COVERAGE_CLIENT_ID to the API application's client ID for v2 audience validation. Set ENTRA_TENANT_ID and FOUNDRY_PRINCIPAL_ID to the exact tenant and project managed identity object ID. The API validates signing keys, issuer, expiry, audience, tenant and allowed principal.
4. Create a Foundry remote MCP connection for `https://YOUR-API/mcp/`. Configure the connection for your ingress. If an ingress key is required, store it in the project connection. The application independently requires a signed, request-specific X-ConnectCare-Context header. Use a connection supporting per-request header substitution. A generic MCP playground without this context will receive 401.
5. Set TOOL_TRANSPORT=native, PUBLIC_API_URL=https://YOUR-API and MCP_CONNECTION to the connection name. Update both server and registration settings. Republish the agent definition and restart the API. Check `/coverage/openapi.json` to inspect the exact contract. Verify the project and region support your features before relying on them.

The model-facing MCP calls may read or stage a review. Their provider approval setting is never because these calls cannot apply a business change. FastAPI generates the short-lived per-request context and MCP checks the customer session in the shared database before accepting it. Customer passwords and browser JWTs stay outside the Foundry conversation. After an independent UI confirmation it issues a second, transaction-specific context that never goes to the model. That context can execute only the stored action with matching owner and arguments.

## Optional integrations

Set ENABLE_WEB_SEARCH or ENABLE_CODE_INTERPRETER to true only with a compatible deployment. Republish after changing either. The instructions restrict web search to public equipment details and code execution to anonymized aggregates. The current UI renders text and source references. It does not display generated files.

OUTLOOK_CONNECTION and OUTLOOK_DRAFT_TOOL are opt-in catalog connection settings. Only a draft operation name is accepted and provider approval requests are declined by the runtime. Use in-chat drafts. Tenant-specific connector availability, permissions and actual mail delivery are outside this pilot.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| 401 or 403 in Azure | Tenant, deployment access, project connection identity, API principal and Search roles |
| No policy evidence | Source ingestion, connection URL, IQ_MCP_VERSION, Search access and network reachability |
| Missing tools after a change | Republish the agent, restart both services and begin a new conversation |
| Session lost after login | Check the UI hostname, cookie settings, system time, trusted proxy headers and shared signing keys. |
| MCP 401 or 421 | Active customer session, signed header, trailing slash, API server time and matching PUBLIC_API_URL host |
| Local assistant appears | Check AGENT_MODE and restart the API after editing .env |
| Hosted service times out | Inspect Foundry traces and API logs. Keep a failed coverage check unknown. Never paste secrets into chat. |

## Reference documentation

- [Foundry function calling](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling)
- [Connect agents to Foundry IQ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect)
- [Foundry OpenAPI tools](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/openapi)
- [Geoapify MCP](https://apidocs.geoapify.com/docs/mcp)
