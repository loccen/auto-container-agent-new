"""
Analyzer 模块 - AI 分析大脑

负责与 LLM 交互，分析项目上下文并返回结构化元数据。
支持两种模式：
1. API 模式：自动调用 OpenAI API 兼容的服务
2. 手动模式：提示用户手动粘贴到 Web 应用
"""

import json
from typing import Dict, Optional, Any
from dataclasses import dataclass
from loguru import logger
import sys

from autocontainer.utils.config import Config
from autocontainer.core.scanner import ProjectContext


# 只在 API 模式下导入 openai
if Config.is_api_mode():
    try:
        from openai import OpenAI
    except ImportError:
        logger.warning("未安装 openai 包。请运行: pip install openai")


@dataclass
class ProjectMetadata:
    """项目元数据"""
    
    language: str  # 主要编程语言
    language_version: str  # 语言版本
    build_tool: str  # 构建工具
    dependencies: list  # 依赖列表
    entry_command: str  # 启动命令
    ports: list  # 监听端口
    external_services: list  # 外部服务依赖
    environment_variables: list  # 需要的环境变量
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "language": self.language,
            "language_version": self.language_version,
            "build_tool": self.build_tool,
            "dependencies": self.dependencies,
            "entry_command": self.entry_command,
            "ports": self.ports,
            "external_services": self.external_services,
            "environment_variables": self.environment_variables
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "ProjectMetadata":
        """从字典创建"""
        return cls(
            language=data.get("language", "unknown"),
            language_version=data.get("language_version", ""),
            build_tool=data.get("build_tool", ""),
            dependencies=data.get("dependencies", []),
            entry_command=data.get("entry_command", ""),
            ports=data.get("ports", []),
            external_services=data.get("external_services", []),
            environment_variables=data.get("environment_variables", [])
        )


class ProjectAnalyzer:
    """项目分析器"""
    
    def __init__(self, use_fallback: bool = False):
        """
        初始化项目分析器
        
        Args:
            use_fallback: 是否使用备用 API
        """
        self.mode = Config.LLM_MODE
        
        if Config.is_api_mode():
            # API 模式：初始化 OpenAI 客户端
            if use_fallback and Config.FALLBACK_API_KEY:
                self.client = OpenAI(
                    api_key=Config.FALLBACK_API_KEY,
                    base_url=Config.FALLBACK_API_BASE
                )
                self.model = Config.FALLBACK_MODEL_NAME
                logger.info(f"使用备用 API: {Config.FALLBACK_API_BASE}")
            else:
                if not Config.OPENAI_API_KEY:
                    raise ValueError("未配置 OPENAI_API_KEY。请在 .env 文件中配置 API 密钥。")
                
                self.client = OpenAI(
                    api_key=Config.OPENAI_API_KEY,
                    base_url=Config.OPENAI_API_BASE
                )
                self.model = Config.OPENAI_MODEL_NAME
                logger.info(f"LLM 配置: {Config.get_llm_info()}")
        else:
            # 手动模式
            self.client = None
            self.model = None
            logger.info("LLM 配置: 手动模式")
    
    def _build_analysis_prompt(self, context: ProjectContext) -> str:
        """
        构建分析提示词
        
        Args:
            context: 项目上下文
            
        Returns:
            str: 分析提示词
        """
        prompt = f"""# 项目分析任务

你是一位云原生架构师，请分析以下项目的上下文信息，并返回严格的 JSON 格式元数据。

## 项目信息

**项目路径**: {context.project_path}
**总文件数**: {context.total_files}
**检测到的配置文件**: {len(context.detected_files)}

## 配置文件内容

"""
        
        # 添加配置文件内容
        for file_name, content in context.file_contents.items():
            prompt += f"\n### {file_name}\n\n```\n{content}\n```\n"
        
        prompt += """

## 分析要求

请分析以上项目信息，并返回以下 JSON 格式的元数据（**只返回 JSON，不要有其他任何文字**）：

```json
{
  "language": "主要编程语言（如 python, javascript, java, go）",
  "language_version": "语言版本（如 3.11, 18, 17, 1.21）",
  "build_tool": "构建工具（如 pip, npm, maven, go）",
  "dependencies": [
    {"name": "依赖名称", "version": "版本号"}
  ],
  "entry_command": "启动命令（如 python app.py, npm start, java -jar app.jar）",
  "ports": [监听端口号列表],
  "external_services": [
    {"type": "服务类型（如 redis, mysql, postgresql）", "version": "版本"}
  ],
  "environment_variables": ["需要的环境变量列表"]
}
```

**重要提示**：
1. 只返回 JSON 对象，不要有任何解释文字
2. 如果某个信息无法确定，使用合理的默认值
3. 端口号从配置文件或代码中推断
4. 外部服务从依赖列表和代码中识别
"""
        
        return prompt
    
    def _call_api(self, prompt: str) -> str:
        """
        调用 LLM API
        
        Args:
            prompt: 提示词
            
        Returns:
            str: LLM 响应
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位云原生架构师和 DevOps 专家，擅长分析各种编程语言的项目结构。请严格按照要求返回 JSON 格式的分析结果。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # 降低随机性，提高一致性
                response_format={"type": "json_object"}  # 强制 JSON 输出（某些模型支持）
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            logger.error(f"API 调用失败: {e}")
            raise
    
    def _manual_interaction(self, prompt: str) -> str:
        """
        手动交互模式
        
        Args:
            prompt: 提示词
            
        Returns:
            str: 用户粘贴的 LLM 响应
        """
        print("\n" + "=" * 80)
        print("📋 手动模式：请按以下步骤操作")
        print("=" * 80)
        
        print("\n1️⃣ 复制以下提示词：\n")
        print("-" * 80)
        print(prompt)
        print("-" * 80)
        
        print("\n2️⃣ 将上述提示词粘贴到您喜欢的 LLM Web 应用中（如 ChatGPT、Claude、Gemini 等）")
        
        print("\n3️⃣ 获取 LLM 的 JSON 响应后，粘贴到下方（输入完成后按 Ctrl+D 或 Ctrl+Z 结束）：\n")
        
        # 读取多行输入
        lines = []
        try:
            while True:
                line = input()
                lines.append(line)
        except EOFError:
            pass
        
        response = '\n'.join(lines)
        
        if not response.strip():
            raise ValueError("未接收到 LLM 响应，请重新运行并粘贴响应内容。")
        
        logger.info("已接收到 LLM 响应")
        return response
    
    def _parse_response(self, response: str) -> Dict:
        """
        解析 LLM 响应
        
        Args:
            response: LLM 响应文本
            
        Returns:
            Dict: 解析后的 JSON 数据
        """
        # 尝试提取 JSON（处理可能包含 markdown 代码块的情况）
        response = response.strip()
        
        # 去除 markdown 代码块标记
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        
        if response.endswith("```"):
            response = response[:-3]
        
        response = response.strip()
        
        try:
            data = json.loads(response)
            logger.info("成功解析 JSON 响应")
            return data
        except json.JSONDecodeError as e:
            logger.error(f"JSON 解析失败: {e}")
            logger.debug(f"响应内容: {response[:500]}")
            raise ValueError(f"无效的 JSON 响应: {e}")
    
    def analyze(self, context: ProjectContext, max_retries: int = 2) -> ProjectMetadata:
        """
        分析项目上下文
        
        Args:
            context: 项目上下文
            max_retries: 最大重试次数
            
        Returns:
            ProjectMetadata: 项目元数据
        """
        logger.info(f"开始分析项目: {context.project_path}")
        
        # 构建提示词
        prompt = self._build_analysis_prompt(context)
        
        # 获取 LLM 响应
        for attempt in range(max_retries + 1):
            try:
                if Config.is_api_mode():
                    # API 自动化模式
                    logger.info(f"调用 LLM API (尝试 {attempt + 1}/{max_retries + 1})...")
                    response = self._call_api(prompt)
                else:
                    # 手动模式
                    response = self._manual_interaction(prompt)
                
                # 解析响应
                data = self._parse_response(response)
                
                # 创建元数据对象
                metadata = ProjectMetadata.from_dict(data)
                
                logger.success(f"项目分析完成: {metadata.language} {metadata.language_version}")
                return metadata
            
            except Exception as e:
                logger.warning(f"分析失败 (尝试 {attempt + 1}/{max_retries + 1}): {e}")
                
                if attempt < max_retries:
                    logger.info("重试中...")
                    continue
                else:
                    # 最后一次尝试失败，尝试使用备用 API
                    if Config.is_api_mode() and Config.FALLBACK_API_KEY and not hasattr(self, '_used_fallback'):
                        logger.warning("主 API 失败，切换到备用 API...")
                        self._used_fallback = True
                        fallback_analyzer = ProjectAnalyzer(use_fallback=True)
                        return fallback_analyzer.analyze(context, max_retries=1)
                    else:
                        raise


def analyze_project(context: ProjectContext) -> ProjectMetadata:
    """
    便捷函数：分析项目
    
    Args:
        context: 项目上下文
        
    Returns:
        ProjectMetadata: 项目元数据
    """
    analyzer = ProjectAnalyzer()
    return analyzer.analyze(context)
