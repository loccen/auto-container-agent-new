"""
配置管理模块

管理 AutoContainer 的全局配置,包括 API 密钥、默认设置等。
"""

import os
from typing import Optional
from pathlib import Path


class Config:
    """配置管理类"""
    
    # API 配置
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    # 默认 LLM 提供商 (gemini 或 openai)
    DEFAULT_LLM_PROVIDER: str = os.getenv("DEFAULT_LLM_PROVIDER", "gemini")
    
    # Gemini 模型配置
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
    
    # OpenAI 模型配置
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4")
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE")
    
    # Scanner 配置
    # 需要忽略的目录模式列表
    IGNORE_DIRS: list = [
        ".git", "node_modules", "__pycache__", ".pytest_cache",
        "dist", "build", ".next", ".nuxt", "venv", "env",
        ".venv", "target", "bin", "obj", ".idea", ".vscode",
        "coverage", ".coverage", "*.egg-info"
    ]
    
    # 需要忽略的文件模式列表
    IGNORE_FILES: list = [
        "*.pyc", "*.pyo", "*.log", "*.tmp", "*.swp", "*.bak",
        "*.jpg", "*.jpeg", "*.png", "*.gif", "*.bmp", "*.ico",
        "*.mp4", "*.avi", "*.mov", "*.mp3", "*.wav",
        "*.zip", "*.tar", "*.gz", "*.rar",
        ".DS_Store", "Thumbs.db"
    ]
    
    # 需要扫描的配置文件模式列表
    CONFIG_FILES: list = [
        "requirements.txt", "pyproject.toml", "setup.py", "Pipfile",
        "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
        "pom.xml", "build.gradle", "settings.gradle", "gradle.properties",
        "go.mod", "go.sum",
        "composer.json", "composer.lock",
        "Gemfile", "Gemfile.lock",
        "Cargo.toml", "Cargo.lock",
        "docker-compose.yml", "docker-compose.yaml",
        "Dockerfile", "nginx.conf", "apache.conf",
        ".env.example", "README.md"
    ]
    
    # 最大上下文文件大小（字节）
    MAX_FILE_SIZE: int = 1024 * 1024  # 1MB
    
    # 自我修复最大尝试次数
    MAX_RETRY_ATTEMPTS: int = 3
    
    @classmethod
    def validate(cls) -> bool:
        """
        验证配置是否有效
        
        Returns:
            bool: 配置是否有效
        """
        if cls.DEFAULT_LLM_PROVIDER == "gemini" and not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY 未设置。请在 .env 文件中配置或通过环境变量设置。")
        
        if cls.DEFAULT_LLM_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY 未设置。请在 .env 文件中配置或通过环境变量设置。")
        
        return True
    
    @classmethod
    def get_templates_dir(cls) -> Path:
        """
        获取模板目录路径
        
        Returns:
            Path: 模板目录路径
        """
        return Path(__file__).parent.parent / "templates"
