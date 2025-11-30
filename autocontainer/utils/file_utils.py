"""
文件工具模块

提供文件和目录操作相关的工具函数。
"""

import os
from pathlib import Path
from typing import List, Optional
import pathspec
from loguru import logger


def is_text_file(file_path: Path, max_size: int = 1024 * 1024) -> bool:
    """
    判断文件是否为文本文件
    
    Args:
        file_path: 文件路径
        max_size: 最大文件大小（字节），默认 1MB
        
    Returns:
        bool: 是否为文本文件
    """
    # 检查文件大小
    try:
        if file_path.stat().st_size > max_size:
            logger.debug(f"文件 {file_path} 超过最大大小限制 {max_size} 字节")
            return False
    except OSError:
        return False
    
    # 检查文件扩展名
    text_extensions = {
        '.txt', '.md', '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.go',
        '.rs', '.c', '.cpp', '.h', '.hpp', '.cs', '.php', '.rb', '.scala',
        '.sh', '.bash', '.zsh', '.fish', '.yaml', '.yml', '.json', '.xml',
        '.toml', '.ini', '.conf', '.config', '.env', '.gitignore',
        '.dockerignore', '.editorconfig', '.html', '.css', '.scss', '.sass',
        '.less', '.sql', '.gradle', '.properties', '.lock', '.sum'
    }
    
    if file_path.suffix.lower() in text_extensions:
        return True
    
    # 检查特殊文件名
    special_filenames = {
        'Dockerfile', 'Makefile', 'Rakefile', 'Gemfile', 'Pipfile',
        'requirements.txt', 'package.json', 'pom.xml', 'build.gradle',
        'go.mod', 'Cargo.toml', 'composer.json', 'README', 'LICENSE',
        'CHANGELOG', 'CONTRIBUTING'
    }
    
    if file_path.name in special_filenames:
        return True
    
    # 尝试读取文件头部判断是否为文本
    try:
        with open(file_path, 'rb') as f:
            chunk = f.read(1024)
            # 检查是否包含 null 字节（二进制文件的特征）
            if b'\x00' in chunk:
                return False
            # 尝试解码为 UTF-8
            try:
                chunk.decode('utf-8')
                return True
            except UnicodeDecodeError:
                return False
    except (OSError, PermissionError):
        return False


def read_file_content(file_path: Path, max_size: int = 1024 * 1024) -> Optional[str]:
    """
    读取文件内容
    
    Args:
        file_path: 文件路径
        max_size: 最大文件大小（字节）
        
    Returns:
        Optional[str]: 文件内容，如果读取失败则返回 None
    """
    try:
        if file_path.stat().st_size > max_size:
            logger.warning(f"文件 {file_path} 超过最大大小限制，跳过读取")
            return None
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except (OSError, PermissionError, UnicodeDecodeError) as e:
        logger.warning(f"无法读取文件 {file_path}: {e}")
        return None


def create_pathspec_from_patterns(patterns: List[str]) -> pathspec.PathSpec:
    """
    从模式列表创建 PathSpec 对象
    
    Args:
        patterns: gitignore 风格的模式列表
        
    Returns:
        pathspec.PathSpec: PathSpec 对象
    """
    return pathspec.PathSpec.from_lines('gitwildmatch', patterns)


def should_ignore_path(path: Path, ignore_spec: pathspec.PathSpec, base_path: Path) -> bool:
    """
    判断路径是否应该被忽略
    
    Args:
        path: 待检查的路径
        ignore_spec: PathSpec 对象
        base_path: 基础路径（用于计算相对路径）
        
    Returns:
        bool: 是否应该忽略
    """
    try:
        relative_path = path.relative_to(base_path)
        # pathspec 需要使用 POSIX 风格的路径
        posix_path = relative_path.as_posix()
        
        # 对于目录，需要添加尾部斜杠
        if path.is_dir():
            posix_path += '/'
        
        return ignore_spec.match_file(posix_path)
    except ValueError:
        # 如果路径不在 base_path 下，返回 False
        return False


def get_directory_tree(
    directory: Path,
    ignore_spec: Optional[pathspec.PathSpec] = None,
    max_depth: int = 3,
    current_depth: int = 0
) -> str:
    """
    生成目录树结构字符串
    
    Args:
        directory: 目录路径
        ignore_spec: PathSpec 对象（用于过滤）
        max_depth: 最大深度
        current_depth: 当前深度
        
    Returns:
        str: 目录树字符串
    """
    if current_depth >= max_depth:
        return ""
    
    tree_lines = []
    indent = "  " * current_depth
    
    try:
        items = sorted(directory.iterdir(), key=lambda x: (not x.is_dir(), x.name))
        
        for item in items:
            # 检查是否应该忽略
            if ignore_spec and should_ignore_path(item, ignore_spec, directory):
                continue
            
            if item.is_dir():
                tree_lines.append(f"{indent}📁 {item.name}/")
                # 递归处理子目录
                subtree = get_directory_tree(item, ignore_spec, max_depth, current_depth + 1)
                if subtree:
                    tree_lines.append(subtree)
            else:
                tree_lines.append(f"{indent}📄 {item.name}")
    
    except PermissionError:
        tree_lines.append(f"{indent}❌ [权限被拒绝]")
    
    return "\n".join(tree_lines)


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        str: 格式化后的文件大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"
