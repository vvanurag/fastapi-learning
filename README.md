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

## 3. Structuring a real app
- [ ] `APIRouter`: splitting routes into files
- [x] Dependency injection with `Depends`
- [ ] Settings from environment variables (`pydantic-settings`), with no secrets in code
- [x] Lifespan: startup and shutdown, shared clients
- [ ] Project layout: `routers/`, `models/`, `services/`, `core/config.py`

## 4. Errors and middleware
- [x] `HTTPException`, custom exception handlers, one consistent error shape
- [x] Middleware: request IDs, body size limits, timing
- [ ] CORS

## 5. Security
- [x] Password hashing, JWT tokens, `HTTPBearer` / OAuth2 password flow
- [x] Authorization: roles and scopes, 401 vs 403
- [x] Rate limiting, input sanitisation, prompt injection
- [x] API keys for service-to-service calls
- [ ] HTTPS in production

## 6. Data
- [x] Raw SQL with parameters, never string formatting
- [ ] An ORM: SQLAlchemy (or SQLModel), with sessions handed out through `Depends`
- [ ] Database migrations with Alembic
- [ ] Async database drivers (asyncpg for Postgres)
- [ ] Pagination (limit/offset or cursor)

## 7. Talking to other services
- [x] `httpx.AsyncClient`, timeouts, error mapping
- [x] Concurrent calls with `asyncio.gather`
- [ ] Retries with backoff (e.g. `tenacity`)
- [ ] Background tasks (`BackgroundTasks`), and when to use a real queue (Celery, RQ)
- [ ] Streaming responses (`StreamingResponse`, server-sent events)
- [ ] WebSockets (basic awareness)

## 8. Testing
- [ ] `pytest` + FastAPI's `TestClient` (or `httpx.AsyncClient` for async tests)
- [ ] Overriding dependencies in tests (`app.dependency_overrides`)
- [ ] Mocking outside calls
- [ ] Test coverage

## 9. Production
- [x] Logging with request IDs (structured logging still to do)
- [x] Health checks (readiness checks still to do)
- [ ] Docker: a Dockerfile for a service, docker-compose for several services
- [ ] Running with multiple workers (`uvicorn --workers`, or gunicorn)
- [ ] Pinned dependencies (`requirements.txt` with versions, or `uv` / Poetry)
- [ ] Basic CI: run the tests on every push

## 10. AI and LLM services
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
