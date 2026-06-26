"""日志配置"""

import logging
import sys
from pathlib import Path

from config import get_settings


def setup_logger(
    name: str = "deepdive",
    level: str | None = None,
    log_file: str | None = None,
) -> logging.Logger:
    """配置并返回 logger

    Args:
        name: logger 名称
        level: 日志级别，不传则从 config 读取
        log_file: 日志文件路径（可选）

    Returns:
        配置好的 logger
    """
    settings = get_settings()
    level = level or settings.log_level

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # 避免重复添加 handler
    if logger.handlers:
        return logger

    # 日志格式
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台输出
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件输出（可选）
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# 全局 logger
logger = setup_logger()
