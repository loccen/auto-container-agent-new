"""
配置管理模块

管理 AutoContainer 的全局配置，支持所有 OpenAI API 兼容的 LLM。
"""

import os
from typing import Optional
from pathlib import Path


class Config:
    """配置管理类"""
    
    # ==================== LLM 工作模式 ====================
    
    # LLM 工作模式: api (API自动化) 或 manual (手动模式)
    LLM_MODE: str = os.getenv("LLM_MODE", "api")
    
    # ==================== OpenAI API 兼容配置 ====================
    
    # API 基础 URL (支持所有 OpenAI API 兼容的服务)
    OPENAI_API_BASE: str = os.getenv(
        "OPENAI_API_BASE",
        "https://api.openai.com/v1"
    )
    
    # API 密钥
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    # 模型名称
    OPENAI_MODEL_NAME: str = os.getenv("OPENAI_MODEL_NAME", "gpt-4")
    
    # ==================== 备用 API 配置（可选）====================
    
    FALLBACK_API_BASE: Optional[str] = os.getenv("FALLBACK_API_BASE")
    FALLBACK_API_KEY: Optional[str] = os.getenv("FALLBACK_API_KEY")
    FALLBACK_MODEL_NAME: Optional[str] = os.getenv("FALLBACK_MODEL_NAME")
    
    # ==================== 日志配置 ====================
    
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE")
    
    # ==================== Scanner 配置 ====================
    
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
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", 1024 * 1024))  # 1MB
    
    # 自我修复最大尝试次数
    MAX_RETRY_ATTEMPTS: int = int(os.getenv("MAX_RETRY_ATTEMPTS", 3))
    
    @classmethod
    def validate(cls) -> bool:
        """
        验证配置是否有效
        
        Returns:
            bool: 配置是否有效
        """
        # 如果是 API 模式，必须配置 API Key
        if cls.LLM_MODE == "api" and not cls.OPENAI_API_KEY:
            return False
        
        # 手动模式不需要 API Key
        if cls.LLM_MODE == "manual":
            return True
        
        return True
    
    @classmethod
    def is_api_mode(cls) -> bool:
        """检查是否为 API 自动化模式"""
        return cls.LLM_MODE == "api"
    
    @classmethod
    def is_manual_mode(cls) -> bool:
        """检查是否为手动模式"""
        return cls.LLM_MODE == "manual"
    
    @classmethod
    def get_templates_dir(cls) -> Path:
        """
        获取模板目录路径
        
        Returns:
            Path: 模板目录路径
        """
        return Path(__file__).parent.parent / "templates"
    
    @classmethod
    def get_llm_info(cls) -> str:
        """
        获取 LLM 配置信息
        
        Returns:
            str: LLM 配置信息字符串
        """
        if cls.is_manual_mode():
            return "手动模式 (Manual Mode)"
        else:
            # 从 API Base URL 推断提供商
            provider = "Unknown"
            if "openai.com" in cls.OPENAI_API_BASE:
                provider = "OpenAI"
            elif "generativelanguage.googleapis.com" in cls.OPENAI_API_BASE:
                provider = "Gemini"
            elif "deepseek.com" in cls.OPENAI_API_BASE:
                provider = "DeepSeek"
            elif "aliyuncs.com" in cls.OPENAI_API_BASE:
                provider = "阿里云百炼"
            elif "bigmodel.cn" in cls.OPENAI_API_BASE:
                provider = "智谱 AI"
            elif "moonshot.cn" in cls.OPENAI_API_BASE:
                provider = "Moonshot"
            elif "siliconflow.cn" in cls.OPENAI_API_BASE:
                provider = "硅基流动"
            elif "localhost" in cls.OPENAI_API_BASE or "127.0.0.1" in cls.OPENAI_API_BASE:
                provider = "本地 Ollama"
            
            return f"API 模式 - {provider} ({cls.OPENAI_MODEL_NAME})"

