"""FastAPI application setup."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import research, models, templates
from db.models import Database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — init DB on startup."""
    db = Database()
    await db.init()
    
    # 启动时初始化向量数据库表
    from agent.search_router import get_search_router
    router = get_search_router()
    await router.vector_store.init_table()

    yield
    # Cleanup
    await router.close()


app = FastAPI(
    title="DeepDive",
    description="Multi-Agent Deep Research System",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(research.router)
app.include_router(models.router)
app.include_router(templates.router)

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}
