# FastAPI learning path

Topics to learn as a software developer working with FastAPI, in learning order.
Ticked items are ones I have covered with hands-on code.

Live page: https://vvanurag.github.io/fastapi-learning/

## 1. Foundations
- [x] HTTP basics: methods (GET/POST/PUT/PATCH/DELETE), status codes, headers, JSON bodies
- [x] REST design: resources as nouns, versioned URLs like `/v1/...`
- [x] Python type hints: basic types, `list[str]`, `str | None`, `Literal`, `Annotated`; plain Python ignores them, FastAPI uses them to convert, validate and document
- [x] async/await: what an event loop is, when `async def` helps

## 2. Core FastAPI
- [x] Creating the app, routes, running with uvicorn
- [x] Path parameters, query parameters, request bodies
- [x] Pydantic models for input and output, `response_model`
- [x] Validation: `Field`, constraints, custom validators, `extra="forbid"`
- [x] Automatic docs: Swagger at `/docs`, `/openapi.json`
- [ ] Tags, summaries and `responses={...}` so the docs are complete
- [ ] Streaming responses (`StreamingResponse`, server-sent events)
- [ ] WebSockets (basic awareness)

## 3. Designing JSON payloads
- [x] A payload is a contract: write it as Pydantic models, with separate request and response models
- [x] Nested objects for related fields (e.g. `period: {start, end}`); `snake_case` names, ISO 8601 dates, UTC timestamps
- [x] Limits on every field and list, fixed choices with `Literal`, unknown fields rejected
- [x] Sensible defaults; required fields kept to the minimum
- [x] Response envelope `{"data": ..., "meta": ...}` with a request ID
- [x] One error shape everywhere
- [x] Versioning: adding an optional field is safe; renaming or removing one needs `/v2`
- [x] Return evidence with conclusions; example payloads shown in `/docs`
- [ ] Partial updates (PATCH): all-optional models, "missing" vs `null` (`exclude_unset`)
- [ ] Pagination in responses (`items`, `next_cursor`, `total`; limit/offset or cursor)
- [ ] Idempotency keys, so a retried POST doesn't create the same thing twice
- [ ] Bulk payloads: a list of items in, a result per item out

## 4. Building microservices
- [x] What a microservice is: one job, its own data, talks to others over HTTP
- [x] How a service takes input: path, query, headers, body
- [x] One request step by step: server → middleware → validation → dependencies → handler → response
- [x] Each service owns its own database; other services go through its API
- [x] Calling another service with `httpx.AsyncClient`: timeouts, service key, request ID passed along
- [x] Mapping downstream failures to 404 / 502 / 503
- [x] Concurrent calls with `asyncio.gather`
- [x] Health checks (readiness checks still to do)
- [x] Stateless services, so several copies can run side by side
- [ ] Settings from environment variables (`pydantic-settings`), with no secrets in code
- [ ] Retries with backoff (e.g. `tenacity`)
- [ ] Long-running work: the job pattern, `BackgroundTasks`, and when to use a real queue (Celery, RQ)
- [ ] Message queues between services (Kafka, RabbitMQ: awareness)
- [ ] Docker: a Dockerfile per service, docker-compose to run several together

## 5. Structuring a real app
- [ ] `APIRouter`: splitting routes into files
- [x] Dependency injection with `Depends`
- [x] Lifespan: startup and shutdown, shared clients
- [ ] Project layout: `routers/`, `models/`, `services/`, `core/config.py`

## 6. Errors and middleware
- [x] `HTTPException`, custom exception handlers, one consistent error shape
- [x] Middleware: request IDs, body size limits, timing
- [ ] CORS

## 7. Security

### Authentication (who are you?)
- [x] Password hashing; never storing plain passwords
- [x] A login endpoint that issues a JWT; `HTTPBearer` / OAuth2 password flow to read it
- [x] Checking tokens properly: expiry, issuer, audience, a fixed algorithm list
- [x] Login lockout after repeated failures (429)
- [x] API keys for service-to-service calls, compared in constant time
- [ ] Token expiry and refresh tokens: short-lived access tokens, a refresh token to get a new one
- [ ] OAuth2 / OpenID Connect with a company identity provider (Azure AD, Okta, Google): the service only verifies their tokens, using the provider's public keys (JWKS)
- [ ] Logout and revoking tokens (a JWT stays valid until it expires)
- [ ] Where the client keeps the token: `Authorization` header vs cookies

### Authorization (what may you do?)
- [x] Roles and scopes; 401 (who are you?) vs 403 (not allowed)
- [x] Ownership checks: a user can only reach their own records

### Other protections
- [x] Rate limiting, input sanitisation, prompt injection
- [ ] HTTPS in production

## 8. Data
- [x] Raw SQL with parameters, never string formatting
- [ ] An ORM: SQLAlchemy (or SQLModel), with sessions handed out through `Depends`
- [ ] Database migrations with Alembic
- [ ] Async database drivers (asyncpg for Postgres)

## 9. Testing
- [ ] `pytest` + FastAPI's `TestClient` (or `httpx.AsyncClient` for async tests)
- [ ] Overriding dependencies in tests (`app.dependency_overrides`)
- [ ] Mocking outside calls
- [ ] Test coverage

## 10. Production
- [x] Logging with request IDs (structured logging still to do)
- [ ] Running with multiple workers (`uvicorn --workers`, or gunicorn)
- [ ] Pinned dependencies (`requirements.txt` with versions, or `uv` / Poetry)
- [ ] Basic CI: run the tests on every push

## 11. AI and LLM services
- [x] An LLM behind an API, structured output, guardrails
- [ ] Streaming LLM responses to the client
- [x] Exposing an API as MCP tools
- [ ] Caching repeated LLM calls (in memory, or Redis)

## Next up
1. Testing: pytest, TestClient, dependency overrides
2. APIRouter + settings: structure a service the way a team repo looks
3. SQLAlchemy + Alembic
4. Docker
5. Streaming responses
