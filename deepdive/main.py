"""Application entry point — 启动 FastAPI 服务"""

import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

import uvicorn
from config import get_settings
from api.app import app


def main():
    """启动 FastAPI 服务"""
    settings = get_settings()
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )


if __name__ == "__main__":
    main()
