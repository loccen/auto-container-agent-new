#!/usr/bin/env python3
"""
Scanner 模块演示脚本

演示如何使用 ProjectScanner 扫描示例项目。
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from autocontainer.core.scanner import ProjectScanner
from autocontainer.utils.logger import setup_logger
from loguru import logger


def main():
    """主函数"""
    # 设置日志
    setup_logger(log_level="INFO")
    
    logger.info("=" * 60)
    logger.info("Scanner 模块演示")
    logger.info("=" * 60)
    
    # 扫描示例项目
    example_project = project_root / "examples" / "sample-python"
    
    if not example_project.exists():
        logger.error(f"示例项目不存在: {example_project}")
        return
    
    logger.info(f"\n正在扫描示例项目: {example_project}\n")
    
    # 创建扫描器并扫描
    scanner = ProjectScanner(str(example_project))
    context = scanner.scan()
    
    # 显示结果
    logger.info("\n" + "=" * 60)
    logger.success("扫描完成!")
    logger.info("=" * 60)
    
    print(f"\n{scanner.get_summary()}\n")
    
    print("检测到的配置文件:")
    for file in context.detected_files:
        print(f"  📄 {file}")
    
    print(f"\n目录结构 (前3层):")
    print(context.directory_structure)
    
    print("\n配置文件内容预览:")
    for file_name, content in context.file_contents.items():
        print(f"\n--- {file_name} ---")
        # 只显示前 10 行
        lines = content.split('\n')
        preview_lines = lines[:10]
        print('\n'.join(preview_lines))
        if len(lines) > 10:
            print(f"... (还有 {len(lines) - 10} 行)")
    
    print("\n" + "=" * 60)
    logger.success("演示完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
