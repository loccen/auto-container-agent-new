#!/usr/bin/env python3
"""
完整工作流演示脚本

演示 AutoContainer-Agent 的完整工作流：
Scanner (扫描) → Analyzer (分析) → Generator (生成)
"""

import sys
import json
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv()

from autocontainer.core.scanner import scan_project
from autocontainer.core.analyzer import ProjectMetadata
from autocontainer.core.generator import generate_docker_configs
from autocontainer.utils.logger import setup_logger
from autocontainer.utils.config import Config
from loguru import logger


def load_sample_metadata() -> ProjectMetadata:
    """
    加载示例元数据（用于演示 Generator）
    
    Returns:
        ProjectMetadata: 示例元数据
    """
    return ProjectMetadata(
        language="python",
        language_version="3.11",
        build_tool="pip",
        dependencies=[
            {"name": "flask", "version": "2.3.0"},
            {"name": "redis", "version": "4.5.0"},
            {"name": "python-dotenv", "version": "1.0.0"},
            {"name": "gunicorn", "version": "21.2.0"}
        ],
        entry_command="gunicorn -w 4 -b 0.0.0.0:5000 app:app",
        ports=[5000],
        external_services=[
            {"type": "redis", "version": "7.2"}
        ],
        environment_variables=[
            "REDIS_HOST",
            "REDIS_PORT",
            "FLASK_ENV"
        ]
    )


def main():
    """主函数"""
    # 设置日志
    setup_logger(log_level="INFO")
    
    logger.info("=" * 80)
    logger.info("AutoContainer-Agent 完整工作流演示")
    logger.info("=" * 80)
    
    # 示例项目路径
    example_project = project_root / "examples" / "sample-python"
    
    if not example_project.exists():
        logger.error(f"示例项目不存在: {example_project}")
        return
    
    try:
        # ========== 第一步：Scanner (扫描项目) ==========
        logger.info("\n" + "🔍 步骤 1: 扫描项目".center(80, "="))
        logger.info(f"项目路径: {example_project}\n")
        
        context = scan_project(str(example_project))
        
        logger.success(f"✅ 扫描完成:")
        logger.info(f"   - 检测到 {len(context.detected_files)} 个配置文件")
        logger.info(f"   - 总文件数: {context.total_files}")
        logger.info(f"   - 项目大小: {context.project_size / 1024:.2f} KB")
        
        print("\n配置文件列表:")
        for file in context.detected_files:
            print(f"  📄 {file}")
        
        # ========== 第二步：Analyzer (分析项目) ==========
        logger.info("\n" + "🤖 步骤 2: 分析项目 (使用示例数据)".center(80, "="))
        
        # 由于手动模式需要用户交互，这里使用预定义的示例数据
        if Config.is_manual_mode():
            logger.info("检测到手动模式，使用示例元数据进行演示\n")
            metadata = load_sample_metadata()
        else:
            logger.info("调用 LLM 分析项目...\n")
            from autocontainer.core.analyzer import analyze_project
            metadata = analyze_project(context)
        
        logger.success("✅ 分析完成:")
        logger.info(f"   - 语言: {metadata.language} {metadata.language_version}")
        logger.info(f"   - 构建工具: {metadata.build_tool}")
        logger.info(f"   - 依赖数量: {len(metadata.dependencies)}")
        logger.info(f"   - 监听端口: {', '.join(map(str, metadata.ports))}")
        logger.info(f"   - 外部服务: {len(metadata.external_services)} 个")
        
        print("\n项目元数据:")
        print(json.dumps(metadata.to_dict(), ensure_ascii=False, indent=2))
        
        # ========== 第三步：Generator (生成配置) ==========
        logger.info("\n" + "📦 步骤 3: 生成 Docker 配置".center(80, "="))
        
        output_dir = example_project
        project_name = example_project.name
        
        logger.info(f"输出目录: {output_dir}\n")
        
        files = generate_docker_configs(
            metadata=metadata,
            output_dir=str(output_dir),
            project_name=project_name,
            overwrite=True,  # 覆盖已存在的文件
            environment="production"
        )
        
        logger.success(f"✅ 生成完成，共 {len(files)} 个文件:")
        for filename in files.keys():
            filepath = output_dir / filename
            file_size = filepath.stat().st_size if filepath.exists() else 0
            print(f"  📝 {filename} ({file_size} bytes)")
        
        # ========== 显示生成的文件预览 ==========
        logger.info("\n" + "📄 生成的文件预览".center(80, "="))
        
        for filename, content in files.items():
            print(f"\n{'─' * 80}")
            print(f"📝 {filename}")
            print(f"{'─' * 80}")
            
            # 只显示前 20 行
            lines = content.split('\n')
            preview_lines = lines[:20]
            print('\n'.join(preview_lines))
            
            if len(lines) > 20:
                print(f"\n... (还有 {len(lines) - 20} 行)")
        
        # ========== 完成 ==========
        logger.info("\n" + "=" * 80)
        logger.success("🎉 完整工作流演示完成！")
        logger.info("=" * 80)
        
        print(f"\n生成的文件位于: {output_dir}")
        print("\n下一步操作:")
        print("  1. 查看生成的 Dockerfile 和 docker-compose.yml")
        print("  2. 运行: cd examples/sample-python")
        print("  3. 运行: docker-compose up --build")
        print("  4. 访问: http://localhost:5000")
        
    except Exception as e:
        logger.error(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
