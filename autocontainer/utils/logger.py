"""
日志配置模块

提供统一的日志配置,使用 loguru 进行日志管理。
"""

from loguru import logger
import sys


def setup_logger(log_level: str = "INFO", log_file: str = None) -> None:
    """
    配置日志系统
    
    Args:
        log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 可选的日志文件路径
    """
    # 移除默认的 handler
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=log_level,
        colorize=True
    )
    
    # 如果指定了日志文件,添加文件输出
    if log_file:
        logger.add(
            log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=log_level,
            rotation="10 MB",  # 日志文件达到 10MB 时轮转
            retention="7 days",  # 保留 7 天的日志
            compression="zip"  # 压缩旧日志
        )
    
    logger.info(f"日志系统已初始化,级别: {log_level}")
