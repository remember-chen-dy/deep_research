"""Application entry point — 启动 FastAPI 服务"""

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
