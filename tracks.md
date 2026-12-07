# Python, FastAPI and AI services: learning path

The same learning path, split into five parallel tracks, plus one working app that ties them together.
Ticked = covered with hands-on code.

## 1. FastAPI
The framework itself: building, documenting, structuring, testing and shipping an API.

### Foundations
- [x] HTTP basics: methods (GET/POST/PUT/PATCH/DELETE), status codes, headers, JSON bodies
- [x] REST design: resources as nouns, versioned URLs like `/v1/...`
- [x] Python type hints: FastAPI uses them to convert, validate and document
- [x] async/await: what an event loop is, when `async def` helps

### Core
- [x] Creating the app, routes, running with uvicorn
- [x] Path parameters, query parameters, request bodies
- [x] Pydantic models for input and output, `response_model`
- [x] Automatic docs: Swagger at `/docs`, `/openapi.json`
- [ ] Tags, summaries and `responses={...}` so the docs are complete
- [ ] Streaming responses (`StreamingResponse`, server-sent events)
- [ ] WebSockets (basic awareness)

### Payload design
- [x] A payload is a contract: separate request and response models
- [x] Consistent naming and standard formats: `snake_case`, ISO 8601 dates, UTC timestamps
- [x] Sensible defaults; required fields kept to the minimum
- [x] Response envelope `{"data": ..., "meta": ...}` with a request ID
- [x] One error shape everywhere
- [x] Versioning: adding an optional field is safe; renaming or removing one needs `/v2`
- [x] Return evidence with conclusions; example payloads shown in `/docs`
- [ ] Partial updates (PATCH): "missing" vs `null` (`exclude_unset`)
- [ ] Pagination in responses (`items`, `next_cursor`, `total`)
- [ ] Idempotency keys, so a retried POST doesn't create the same thing twice
- [ ] Bulk payloads: a list of items in, a result per item out

### Structure and errors
- [x] Dependency injection with `Depends`
- [x] Lifespan: startup and shutdown, shared clients
- [x] `HTTPException` and custom exception handlers
- [x] Middleware: request IDs, body size limits, timing
- [ ] `APIRouter`: splitting routes into files
- [ ] Project layout: `routers/`, `models/`, `services/`, `core/config.py`

### Data
- [ ] An ORM: SQLAlchemy (or SQLModel), with sessions handed out through `Depends`
- [ ] Database migrations with Alembic
- [ ] Async database drivers (asyncpg for Postgres)

### Testing
- [ ] `pytest` + FastAPI's `TestClient`
- [ ] Overriding dependencies in tests (`app.dependency_overrides`)
- [ ] Mocking outside calls
- [ ] Test coverage

### Production
- [x] Logging with request IDs (structured logging still to do)
- [ ] Running with multiple workers (`uvicorn --workers`, or gunicorn)
- [ ] Pinned dependencies (`requirements.txt` with versions, or `uv` / Poetry)
- [ ] Basic CI: run the tests on every push

## 2. Validation & security
What comes in and what goes out: validation, authentication, authorization, sanitisation and attacks, including prompt injection.

### Validation
- [x] Types, `Field` constraints (length, pattern, ranges), `Literal` for fixed choices
- [x] Limits on every field and list
- [x] `@field_validator` and `@model_validator` (cross-field rules)
- [x] `extra="forbid"`: unknown fields rejected (blocks mass assignment)
- [x] Path and query parameter validation

### Authentication (who are you?)
- [x] Password hashing; never storing plain passwords
- [x] A login endpoint that issues a JWT; `HTTPBearer` to read it
- [x] Checking tokens properly: expiry, issuer, audience, a fixed algorithm list
- [x] Login lockout after repeated failures (429)
- [x] API keys for service-to-service calls, compared in constant time
- [ ] Token expiry and refresh tokens
- [ ] OAuth2 / OpenID Connect with a company identity provider (verifying tokens with JWKS)
- [ ] Logout and revoking tokens
- [ ] Where the client keeps the token: `Authorization` header vs cookies

### Authorization (what may you do?)
- [x] Roles and scopes; 401 (who are you?) vs 403 (not allowed)
- [x] Ownership checks: a user can only reach their own records

### Sanitisation
- [x] Unicode normalisation, removing control and zero-width characters
- [x] Length limits, trimming
- [x] Masking PII before logging or sending to an LLM
- [ ] HTML escaping when output is shown in a browser (XSS)

### Attacks (OWASP API Top 10)
- [x] SQL injection → parameterised queries
- [x] Rate limiting and request body size limits (413)
- [x] Not leaking internals in error messages
- [x] Prompt injection, in user input and hidden inside data; data fenced in tags
- [ ] CORS settings
- [ ] Secrets only from the environment or a secret manager
- [ ] HTTPS / TLS in production; dependency vulnerability scanning

## 3. Microservices
How a service takes input, owns its data and works with other services.

- [x] What a microservice is: one job, its own data, talks to others over HTTP
- [x] How a service takes input: path, query, headers, body
- [x] One request step by step: server → middleware → validation → dependencies → handler → response
- [x] Each service owns its own database; other services go through its API
- [x] Calling another service with `httpx.AsyncClient`: timeouts, service key, request ID passed along
- [x] Mapping downstream failures to 404 / 502 / 503
- [x] Concurrent calls with `asyncio.gather`
- [x] Health checks (readiness checks still to do)
- [x] Stateless services, so several copies can run side by side
- [ ] Settings from environment variables (`pydantic-settings`)
- [ ] Retries with backoff (e.g. `tenacity`)
- [ ] Long-running work: the job pattern, `BackgroundTasks`, real queues (Celery, RQ)
- [ ] Message queues between services (Kafka, RabbitMQ: awareness)
- [ ] Docker: a Dockerfile per service, docker-compose to run several together

## 4. LLM calls
Calling an LLM from code, using it for reasoning inside a service, feeding its output back, and improving the results.

### Calling an LLM
- [x] An LLM call is an HTTP POST to `/chat/completions` with `messages`
- [x] OpenAI-compatible endpoints work for many models by changing base URL and key
- [x] Parameters: `temperature`, `max_tokens`, model name
- [x] Structured output: a JSON schema in the request, the answer validated with Pydantic
- [x] Handling errors and timeouts
- [x] Recording tokens and time per call
- [ ] API keys from the environment for every provider
- [ ] Streaming tokens to the client
- [ ] Official SDKs vs raw HTTP: when to use which

### LLM inside a service
- [x] LLM behind its own API endpoint
- [x] Split of work: code calculates the numbers, the LLM explains them
- [x] Slow calls: async, timeouts, telling the caller when the LLM is down
- [ ] Fallback when the LLM fails (cached or rule-based answer)
- [ ] Caching repeated LLM calls

### Feeding output back to an LLM
- [x] Repair loop: check the answer in code, send the errors back, ask again
- [x] Reviewer call: a second LLM call checks the first (LLM-as-judge)
- [x] Knowing the limits: small models are weak judges; checks in code catch more
- [ ] Tool-calling loop: the LLM asks for a tool, code runs it, the result goes back
- [ ] Multi-step chains, passing structured output between steps

### Improving
- [x] Prompt engineering: role, rules, delimiters, examples, versioned prompts
- [x] Guardrails in code: numbers must come from the facts, allowed values, no advice, no PII
- [x] Testing LLM output: an eval set, several runs per case, comparing prompt versions
- [x] Fixing the input data instead of the prompt when that is the real cause
- [ ] Unit tests with a fake LLM
- [ ] Logging prompts and answers for monitoring
- [ ] Fine-tuning: when to fine-tune vs prompt vs RAG, LoRA basics

## 5. MCP
Offering tools to AI apps with the Model Context Protocol, and securing them.

- [x] What MCP is: a standard way for AI apps to discover and call tools
- [x] Tools from Python functions (type hints become the tool schema)
- [x] Transports: stdio (local) vs streamable HTTP (remote)
- [x] MCP client: connect, list tools, call tools
- [x] Auth: bearer token on every request, token verification, required scopes
- [x] 401 with `WWW-Authenticate` pointing to the protected-resource metadata
- [x] Forwarding the user's identity to the backend API so its permission rules still apply
- [x] Tool errors returned to the client as errors, not crashes
- [ ] Full OAuth 2.1 flow with an authorization server
- [ ] MCP Inspector for testing a server by hand
- [ ] Resources and prompts (the other two MCP features besides tools)

## Capstone: banking use case
One working app: a bank customer's transactions → numbers worked out in Python → insights written by an LLM, checked, and offered as an API and as MCP tools. Each line shows which track it exercises.

### In the app
- [x] {FastAPI} Public API: login, customer summary and insights endpoints, with Swagger docs
- [x] {FastAPI} One error shape with a request ID; middleware for request IDs and body size
- [x] {FastAPI} Shared HTTP and LLM clients created once in the lifespan
- [x] {Validation & security} Request models with cross-field date rules; unknown fields rejected
- [x] {Validation & security} Password hashing, JWT login, two roles: analysts see any customer, customers only themselves
- [x] {Validation & security} Login lockout, rate limit of 10 requests a minute, 10 KB body limit
- [x] {Validation & security} Free text sanitised, PII masked, a prompt injection hidden in a merchant name caught
- [x] {Microservices} A data service that owns a read-only database; the API calls it with a service key
- [x] {Microservices} Timeouts, request IDs passed along, two calls at once, failures mapped to 502 / 503
- [x] {LLM calls} Facts computed in Python and sent inside tags; JSON output validated with Pydantic
- [x] {LLM calls} Guardrails: every number must come from the facts, direction check, no advice, no PII
- [x] {LLM calls} Repair loop and a reviewer call (an LLM checking an LLM)
- [x] {LLM calls} Prompts v1 → v2 → v3 measured on an eval set: correct story found 6/18 → 18/18
- [x] {MCP} Two MCP tools over HTTP, bearer-token auth with scopes
- [x] {MCP} The user's token forwarded to the API, so a customer still can't read someone else's data

### Not in the app yet
- [ ] {FastAPI} Unit tests with a fake LLM
- [ ] {Microservices} Docker and settings from the environment
- [ ] {LLM calls} Fine-tuning (needs data)
