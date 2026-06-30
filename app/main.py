import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from loguru import logger

from app.api.v1.router import api_router_v1
from app.core.config import settings
from app.core.events import startup_event, shutdown_event
from app.middleware.exception import ExceptionHandlerMiddleware
from app.middleware.logging import LoggingMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting up...")
    await startup_event()
    yield
    logger.info("Application shutting down...")
    await shutdown_event()


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="基于多Agent与LoRA微调的金融智能问答风控系统",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middlewares
app.add_middleware(LoggingMiddleware)
app.add_middleware(ExceptionHandlerMiddleware)

# API routers
app.include_router(api_router_v1, prefix="/api/v1")

# Static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>金融智能问答系统</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 40px; }
            h1 { color: #1a5276; }
            .card { border: 1px solid #ddd; border-radius: 8px; padding: 20px; margin: 15px 0; }
            a { color: #2874a6; text-decoration: none; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1>金融智能问答风控系统</h1>
        <div class="card">
            <h2>API 文档</h2>
            <p><a href="/docs">Swagger UI (/docs)</a></p>
            <p><a href="/redoc">ReDoc (/redoc)</a></p>
        </div>
        <div class="card">
            <h2>前端页面</h2>
            <p><a href="/static/index.html">问答交互页面</a></p>
        </div>
    </body>
    </html>
    """


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        workers=1 if settings.DEBUG else 4,
    )
