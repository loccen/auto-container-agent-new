#!/usr/bin/env python3
"""
Analyzer 模块演示脚本

演示如何使用 ProjectAnalyzer 分析项目（支持 API 和手动两种模式）。
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv()

from autocontainer.core.scanner import scan_project
from autocontainer.core.analyzer import analyze_project
from autocontainer.utils.logger import setup_logger
from autocontainer.utils.config import Config
from loguru import logger
import json


def main():
    """主函数"""
    # 设置日志
    setup_logger(log_level="INFO")
    
    logger.info("=" * 80)
    logger.info("Analyzer 模块演示")
    logger.info("=" * 80)
    
    # 显示 LLM 配置信息
    logger.info(f"\n📌 LLM 配置: {Config.get_llm_info()}")
    
    # 检查配置
    if Config.is_api_mode() and not Config.OPENAI_API_KEY:
        logger.error("\n❌ 错误：未配置 API 密钥")
        print("\n" + "=" * 80)
        print("配置指南：")
        print("=" * 80)
        print("\n方式一：使用 API 自动化模式")
        print("1. 复制 .env.example 为 .env")
        print("2. 编辑 .env 文件，设置以下配置：")
        print("   LLM_MODE=api")
        print("   OPENAI_API_BASE=你的API服务地址")
        print("   OPENAI_API_KEY=你的API密钥")
        print("   OPENAI_MODEL_NAME=模型名称")
        print("\n支持的服务商示例：")
        print("  • OpenAI: https://api.openai.com/v1")
        print("  • DeepSeek: https://api.deepseek.com/v1")
        print("  • 阿里云: https://dashscope.aliyuncs.com/compatible-mode/v1")
        print("  • 智谱 AI: https://open.bigmodel.cn/api/paas/v4")
        print("  • 本地 Ollama: http://localhost:11434/v1")
        
        print("\n方式二：使用手动模式")
        print("1. 复制 .env.example 为 .env")
        print("2. 编辑 .env 文件，设置：")
        print("   LLM_MODE=manual")
        print("3. 运行时，程序会提示您将提示词粘贴到任何 LLM Web 应用")
        
        print("\n" + "=" * 80)
        return
    
    # 扫描示例项目
    example_project = project_root / "examples" / "sample-python"
    
    if not example_project.exists():
        logger.error(f"示例项目不存在: {example_project}")
        return
    
    logger.info(f"\n正在扫描项目: {example_project}\n")
    
    try:
        # 第一步：扫描项目
        context = scan_project(str(example_project))
        logger.success(f"扫描完成: 检测到 {len(context.detected_files)} 个配置文件\n")
        
        # 第二步：分析项目
        logger.info("开始分析项目...\n")
        metadata = analyze_project(context)
        
        # 显示分析结果
        logger.info("\n" + "=" * 80)
        logger.success("分析完成!")
        logger.info("=" * 80)
        
        print("\n📊 项目元数据：\n")
        print(json.dumps(metadata.to_dict(), ensure_ascii=False, indent=2))
        
        print("\n" + "=" * 80)
        print("详细信息：")
        print("=" * 80)
        print(f"\n🔤 语言: {metadata.language} {metadata.language_version}")
        print(f"🔧 构建工具: {metadata.build_tool}")
        print(f"📦 依赖数量: {len(metadata.dependencies)}")
        print(f"🚪 监听端口: {', '.join(map(str, metadata.ports)) if metadata.ports else '无'}")
        print(f"🔌 外部服务: {len(metadata.external_services)} 个")
        print(f"⚙️  环境变量: {len(metadata.environment_variables)} 个")
        print(f"▶️  启动命令: {metadata.entry_command}")
        
        if metadata.dependencies:
            print("\n📦 依赖列表：")
            for dep in metadata.dependencies[:5]:  # 只显示前5个
                print(f"  • {dep.get('name', 'unknown')}: {dep.get('version', 'latest')}")
            if len(metadata.dependencies) > 5:
                print(f"  ... 还有 {len(metadata.dependencies) - 5} 个依赖")
        
        if metadata.external_services:
            print("\n🔌 外部服务：")
            for svc in metadata.external_services:
                print(f"  • {svc.get('type', 'unknown')}: {svc.get('version', 'latest')}")
        
        print("\n" + "=" * 80)
        logger.success("演示完成!")
        print("=" * 80)
    
    except Exception as e:
        logger.error(f"\n❌ 分析失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
