# Capstone: banking use case
One working app that uses all five tracks: a bank customer's transactions → numbers worked out in Python → insights written by an LLM, checked, and offered as an API and as MCP tools.

## api.py | :8300 | FastAPI, Validation & security, Microservices
The public API that people and apps call.
- Login issues a JWT; two roles: analysts see any customer, customers only themselves
- Request models with cross-field date rules; unknown fields rejected
- Rate limit, login lockout, 10 KB body limit, one error shape with a request ID
- Calls the data service (two calls at once) and maps failures to 502 / 503

## data_service.py | :8301 | Microservices, Validation & security
The only service that touches the database.
- Owns a read-only database; others go through its API
- Accepts calls only with the service key, checked in constant time
- Parameterised SQL; returns only the fields callers need

## security.py | | Validation & security
Shared security helpers.
- Password hashing, issuing and checking JWTs
- Cleaning free text, spotting prompt injection
- Masking PII before logging or sending to the LLM

## insights.py | | LLM calls
The logic, with no web code.
- Facts computed in Python: totals, trends, one-offs, new merchants, missing salary
- Prompts v1 / v2 / v3, with the data fenced inside tags
- Guardrails: every number must come from the facts, direction check, no advice, no PII

## llm.py | | LLM calls
One LLM call is one HTTP POST.
- OpenAI-compatible `/chat/completions`, any model behind it
- JSON schema output, validated with Pydantic
- Repair loop: errors sent back to the model; a second call reviews the answer

## mcp_server.py | :8303 | MCP
The API offered to AI assistants as tools.
- Two tools: customer summary and customer insights
- Bearer-token check and required scopes on every request
- Passes the user's token on to the API, so its permission rules still apply

## mcp_client.py | | MCP
What an AI app does.
- Connects with a token, lists the tools, calls them
- Shows the 401 without a token and the 403 for someone else's data

## eval_insights.py | | LLM calls
Testing the LLM's answers.
- 6 customers × 3 runs, each prompt version scored
- Correct story found: v1 6/18 → v3 with fixed facts 18/18

## seed_db.py | |
The test data.
- 6 customers, 6 months, 771 transactions
- Each customer has a planted story; one has a prompt injection hidden in a merchant name

## Not in the app yet
- Unit tests with a fake LLM
- Docker and settings from the environment
- Fine-tuning (needs data)
