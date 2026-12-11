import time
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from database import init_db
from routers import records


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    yield


app = FastAPI(
    title="Personal Finance API",
    description="REST API for personal income and expenses",
    lifespan=lifespan,
)


@app.middleware("http")
async def log_requests(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    start_time: float = time.perf_counter()
    response: Response = await call_next(request)
    duration: float = time.perf_counter() - start_time
    print(
        f"{request.method} {request.url.path} - "
        f"Status: {response.status_code} - Time: {duration:.4f}s"
    )
    return response


app.include_router(records.router)