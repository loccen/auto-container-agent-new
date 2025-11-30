"""
Scanner 模块 - 项目上下文提取器

负责遍历项目目录，智能识别并提取关键配置文件和项目结构信息。
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, asdict
import pathspec
from loguru import logger

from autocontainer.utils.config import Config
from autocontainer.utils.file_utils import (
    is_text_file,
    read_file_content,
    create_pathspec_from_patterns,
    should_ignore_path,
    get_directory_tree,
    format_file_size
)


@dataclass
class ProjectContext:
    """项目上下文数据类"""
    
    project_path: str  # 项目根路径
    detected_files: List[str]  # 检测到的配置文件列表
    file_contents: Dict[str, str]  # 文件内容映射
    directory_structure: str  # 目录结构树
    total_files: int  # 总文件数
    scanned_files: int  # 扫描的文件数
    project_size: int  # 项目总大小（字节）
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """转换为 JSON 字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


class ProjectScanner:
    """项目扫描器"""
    
    def __init__(
        self,
        project_path: str,
        ignore_patterns: Optional[List[str]] = None,
        config_file_patterns: Optional[List[str]] = None,
        max_file_size: Optional[int] = None
    ):
        """
        初始化项目扫描器
        
        Args:
            project_path: 项目根目录路径
            ignore_patterns: 自定义忽略模式列表（可选）
            config_file_patterns: 自定义配置文件模式列表（可选）
            max_file_size: 最大文件大小（字节，可选）
        """
        self.project_path = Path(project_path).resolve()
        
        if not self.project_path.exists():
            raise ValueError(f"项目路径不存在: {self.project_path}")
        
        if not self.project_path.is_dir():
            raise ValueError(f"项目路径不是目录: {self.project_path}")
        
        # 使用配置或自定义模式
        self.ignore_patterns = ignore_patterns or (Config.IGNORE_DIRS + Config.IGNORE_FILES)
        self.config_file_patterns = config_file_patterns or Config.CONFIG_FILES
        self.max_file_size = max_file_size or Config.MAX_FILE_SIZE
        
        # 创建 PathSpec 对象用于过滤
        self.ignore_spec = create_pathspec_from_patterns(self.ignore_patterns)
        
        # 统计数据
        self.total_files = 0
        self.scanned_files = 0
        self.project_size = 0
        
        logger.info(f"初始化项目扫描器: {self.project_path}")
    
    def _should_scan_file(self, file_path: Path) -> bool:
        """
        判断文件是否应该被扫描
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否应该扫描
        """
        # 检查是否在忽略列表中
        if should_ignore_path(file_path, self.ignore_spec, self.project_path):
            return False
        
        # 检查是否为文本文件
        if not is_text_file(file_path, self.max_file_size):
            return False
        
        return True
    
    def _is_config_file(self, file_path: Path) -> bool:
        """
        判断文件是否为配置文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否为配置文件
        """
        file_name = file_path.name
        
        # 精确匹配
        if file_name in self.config_file_patterns:
            return True
        
        # 模式匹配（支持通配符）
        for pattern in self.config_file_patterns:
            if '*' in pattern:
                import fnmatch
                if fnmatch.fnmatch(file_name, pattern):
                    return True
        
        return False
    
    def _scan_directory(self, directory: Path) -> tuple[Set[Path], int, int]:
        """
        递归扫描目录
        
        Args:
            directory: 目录路径
            
        Returns:
            tuple: (配置文件集合, 总文件数, 总大小)
        """
        config_files = set()
        total_files = 0
        total_size = 0
        
        try:
            for item in directory.iterdir():
                # 检查是否应该忽略
                if should_ignore_path(item, self.ignore_spec, self.project_path):
                    logger.debug(f"忽略: {item}")
                    continue
                
                if item.is_dir():
                    # 递归扫描子目录
                    sub_configs, sub_files, sub_size = self._scan_directory(item)
                    config_files.update(sub_configs)
                    total_files += sub_files
                    total_size += sub_size
                
                elif item.is_file():
                    total_files += 1
                    try:
                        file_size = item.stat().st_size
                        total_size += file_size
                    except OSError:
                        pass
                    
                    # 检查是否为配置文件
                    if self._is_config_file(item) and self._should_scan_file(item):
                        config_files.add(item)
                        logger.debug(f"检测到配置文件: {item}")
        
        except PermissionError as e:
            logger.warning(f"无法访问目录 {directory}: {e}")
        
        return config_files, total_files, total_size
    
    def scan(self) -> ProjectContext:
        """
        扫描项目并生成上下文
        
        Returns:
            ProjectContext: 项目上下文对象
        """
        logger.info("开始扫描项目...")
        
        # 扫描目录获取配置文件
        config_files, total_files, total_size = self._scan_directory(self.project_path)
        
        self.total_files = total_files
        self.project_size = total_size
        
        logger.info(f"扫描完成: 总文件数={total_files}, 配置文件数={len(config_files)}, 项目大小={format_file_size(total_size)}")
        
        # 读取配置文件内容
        file_contents = {}
        detected_files = []
        
        for config_file in sorted(config_files):
            relative_path = config_file.relative_to(self.project_path)
            detected_files.append(str(relative_path))
            
            content = read_file_content(config_file, self.max_file_size)
            if content:
                file_contents[str(relative_path)] = content
                self.scanned_files += 1
                logger.debug(f"读取文件内容: {relative_path} ({len(content)} 字符)")
        
        # 生成目录结构树
        logger.info("生成目录结构树...")
        directory_structure = get_directory_tree(
            self.project_path,
            self.ignore_spec,
            max_depth=3
        )
        
        # 创建项目上下文
        context = ProjectContext(
            project_path=str(self.project_path),
            detected_files=detected_files,
            file_contents=file_contents,
            directory_structure=directory_structure,
            total_files=total_files,
            scanned_files=self.scanned_files,
            project_size=total_size
        )
        
        logger.success(f"项目上下文提取完成: 扫描了 {self.scanned_files} 个配置文件")
        
        return context
    
    def get_summary(self) -> str:
        """
        获取扫描摘要
        
        Returns:
            str: 扫描摘要字符串
        """
        return f"""
项目扫描摘要:
- 项目路径: {self.project_path}
- 总文件数: {self.total_files}
- 扫描文件数: {self.scanned_files}
- 项目大小: {format_file_size(self.project_size)}
        """.strip()


def scan_project(project_path: str) -> ProjectContext:
    """
    便捷函数：扫描项目并返回上下文
    
    Args:
        project_path: 项目路径
        
    Returns:
        ProjectContext: 项目上下文对象
    """
    scanner = ProjectScanner(project_path)
    return scanner.scan()
