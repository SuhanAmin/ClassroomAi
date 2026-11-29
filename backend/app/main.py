from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from slowapi import Limiter, _rate_limit_exceeded_handler
# pyrefly: ignore [missing-import]
from slowapi.util import get_remote_address
# pyrefly: ignore [missing-import]
from slowapi.errors import RateLimitExceeded
from app.core.config import settings

# Rate limiter
limiter = Limiter(key_func=get_remote_address)


# Force reload trigger comment
def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        docs_url=f"{settings.API_PREFIX}/docs",
        redoc_url=f"{settings.API_PREFIX}/redoc",
        openapi_url=f"{settings.API_PREFIX}/openapi.json",
    )

    # Rate limiting
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    from app.api.routes.auth import router as auth_router
    from app.api.routes.classes import router as classes_router
    from app.api.routes.lectures import router as lectures_router
    from app.api.routes.notes import router as notes_router
    from app.api.routes.documents import router as documents_router
    from app.api.routes.chat import router as chat_router
    from app.api.routes.analytics import router as analytics_router
    from app.api.routes.live import router as live_router

    app.include_router(auth_router, prefix=settings.API_PREFIX)
    app.include_router(classes_router, prefix=settings.API_PREFIX)
    app.include_router(lectures_router, prefix=settings.API_PREFIX)
    app.include_router(notes_router, prefix=settings.API_PREFIX)
    app.include_router(documents_router, prefix=settings.API_PREFIX)
    app.include_router(chat_router, prefix=settings.API_PREFIX)
    app.include_router(analytics_router, prefix=settings.API_PREFIX)
    app.include_router(live_router, prefix=settings.API_PREFIX)

    @app.get("/")
    async def root():
        return {
            "app": settings.APP_NAME,
            "version": "1.0.0",
            "docs": f"{settings.API_PREFIX}/docs",
        }

    @app.get(f"{settings.API_PREFIX}/health")
    async def health():
        return {"status": "healthy"}

    return app


app = create_app()
