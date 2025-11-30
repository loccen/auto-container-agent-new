"""
Orchestrator 模块 - CLI 命令编排器

提供命令行接口，编排 Scanner、Analyzer、Generator 的执行流程。
"""

import subprocess
import sys
from pathlib import Path
from typing import Optional
from loguru import logger

from autocontainer.core.scanner import scan_project
from autocontainer.core.analyzer import analyze_project, ProjectMetadata
from autocontainer.core.generator import generate_docker_configs
from autocontainer.utils.config import Config
from autocontainer.utils.logger import setup_logger


class Orchestrator:
    """命令编排器"""
    
    def __init__(self, project_path: str, verbose: bool = False):
        """
        初始化编排器
        
        Args:
            project_path: 项目路径
            verbose: 是否显示详细日志
        """
        self.project_path = Path(project_path).resolve()
        self.verbose = verbose
        
        # 设置日志级别
        log_level = "DEBUG" if verbose else "INFO"
        setup_logger(log_level=log_level)
        
        if not self.project_path.exists():
            raise ValueError(f"项目路径不存在: {self.project_path}")
        
        if not self.project_path.is_dir():
            raise ValueError(f"项目路径不是目录: {self.project_path}")
        
        logger.info(f"项目路径: {self.project_path}")
        logger.info(f"LLM 配置: {Config.get_llm_info()}")
    
    def init(self, output_dir: Optional[str] = None, overwrite: bool = False, 
             environment: str = "production") -> bool:
        """
        初始化：扫描、分析、生成配置
        
        Args:
            output_dir: 输出目录（默认为项目根目录）
            overwrite: 是否覆盖已存在的文件
            environment: 环境 (dev, test, production)
            
        Returns:
            bool: 是否成功
        """
        try:
            logger.info("=" * 80)
            logger.info("开始初始化 Docker 配置")
            logger.info("=" * 80)
            
            # 第一步：扫描项目
            logger.info("\n🔍 步骤 1/3: 扫描项目...")
            context = scan_project(str(self.project_path))
            logger.success(f"✅ 扫描完成: 检测到 {len(context.detected_files)} 个配置文件\n")
            
            # 第二步：分析项目
            logger.info("🤖 步骤 2/3: 分析项目...")
            metadata = analyze_project(context)
            logger.success(f"✅ 分析完成: {metadata.language} {metadata.language_version}\n")
            
            # 第三步：生成配置
            logger.info("📦 步骤 3/3: 生成 Docker 配置...")
            
            output_path = Path(output_dir) if output_dir else self.project_path
            project_name = self.project_path.name
            
            generate_docker_configs(
                metadata=metadata,
                output_dir=str(output_path),
                project_name=project_name,
                overwrite=overwrite,
                environment=environment
            )
            
            logger.success(f"✅ 配置文件已生成到: {output_path}\n")
            
            # 显示生成的文件
            files = [
                "Dockerfile",
                "docker-compose.yml",
                ".dockerignore",
                ".devcontainer/devcontainer.json"
            ]
            
            logger.info("生成的文件:")
            for file in files:
                filepath = output_path / file
                if filepath.exists():
                    size = filepath.stat().st_size
                    logger.info(f"  ✓ {file} ({size} bytes)")
            
            # 显示下一步操作
            logger.info("\n" + "=" * 80)
            logger.success("🎉 初始化完成！")
            logger.info("=" * 80)
            logger.info("\n下一步操作:")
            logger.info(f"  1. 查看生成的配置文件")
            logger.info(f"  2. 运行: cd {self.project_path}")
            logger.info(f"  3. 运行: autocontainer build")
            logger.info(f"  4. 运行: autocontainer up")
            
            return True
        
        except Exception as e:
            logger.error(f"\n❌ 初始化失败: {e}")
            if self.verbose:
                import traceback
                traceback.print_exc()
            return False
    
    def build(self, no_cache: bool = False, pull: bool = True) -> bool:
        """
        构建 Docker 镜像
        
        Args:
            no_cache: 是否禁用缓存
            pull: 是否拉取最新基础镜像
            
        Returns:
            bool: 是否成功
        """
        try:
            logger.info("=" * 80)
            logger.info("开始构建 Docker 镜像")
            logger.info("=" * 80)
            
            # 检查 Dockerfile 是否存在
            dockerfile = self.project_path / "Dockerfile"
            if not dockerfile.exists():
                logger.error(f"\n❌ Dockerfile 不存在: {dockerfile}")
                logger.info("提示: 请先运行 'autocontainer init' 生成配置文件")
                return False
            
            # 构建 docker build 命令
            cmd = ["docker", "build"]
            
            if no_cache:
                cmd.append("--no-cache")
            
            if pull:
                cmd.append("--pull")
            
            # 标签名称
            image_name = self.project_path.name.lower()
            cmd.extend(["-t", f"{image_name}:latest"])
            
            # 构建上下文
            cmd.append(str(self.project_path))
            
            logger.info(f"\n执行命令: {' '.join(cmd)}\n")
            
            # 执行构建
            result = subprocess.run(
                cmd,
                cwd=str(self.project_path),
                capture_output=False,
                text=True
            )
            
            if result.returncode == 0:
                logger.success(f"\n✅ 镜像构建成功: {image_name}:latest")
                logger.info("\n下一步操作:")
                logger.info(f"  运行: autocontainer up")
                return True
            else:
                logger.error(f"\n❌ 构建失败，退出码: {result.returncode}")
                
                # 尝试自我修复
                if Config.is_api_mode():
                    logger.info("\n🔧 尝试自我修复...")
                    return self._self_heal_build()
                
                return False
        
        except FileNotFoundError:
            logger.error("\n❌ Docker 未安装或不在 PATH 中")
            logger.info("提示: 请先安装 Docker - https://docs.docker.com/get-docker/")
            return False
        
        except Exception as e:
            logger.error(f"\n❌ 构建失败: {e}")
            if self.verbose:
                import traceback
                traceback.print_exc()
            return False
    
    def up(self, detach: bool = True, build: bool = False, 
           environment: str = "production") -> bool:
        """
        启动 Docker 容器
        
        Args:
            detach: 是否后台运行
            build: 是否先构建镜像
            environment: 环境 (dev, test, production)
            
        Returns:
            bool: 是否成功
        """
        try:
            logger.info("=" * 80)
            logger.info(f"启动 Docker 环境: {environment}")
            logger.info("=" * 80)
            
            # 检查 docker-compose.yml 是否存在
            compose_file = self.project_path / "docker-compose.yml"
            if not compose_file.exists():
                logger.error(f"\n❌ docker-compose.yml 不存在: {compose_file}")
                logger.info("提示: 请先运行 'autocontainer init' 生成配置文件")
                return False
            
            # 构建 docker-compose up 命令
            cmd = ["docker-compose", "up"]
            
            if detach:
                cmd.append("-d")
            
            if build:
                cmd.append("--build")
            
            logger.info(f"\n执行命令: {' '.join(cmd)}\n")
            
            # 执行启动
            result = subprocess.run(
                cmd,
                cwd=str(self.project_path),
                capture_output=False,
                text=True
            )
            
            if result.returncode == 0:
                logger.success("\n✅ 容器启动成功")
                
                if detach:
                    logger.info("\n有用的命令:")
                    logger.info("  查看日志: docker-compose logs -f")
                    logger.info("  停止容器: docker-compose down")
                    logger.info("  重启容器: docker-compose restart")
                
                return True
            else:
                logger.error(f"\n❌ 启动失败，退出码: {result.returncode}")
                return False
        
        except FileNotFoundError:
            logger.error("\n❌ Docker Compose 未安装或不在 PATH 中")
            logger.info("提示: 请先安装 Docker Compose - https://docs.docker.com/compose/install/")
            return False
        
        except Exception as e:
            logger.error(f"\n❌ 启动失败: {e}")
            if self.verbose:
                import traceback
                traceback.print_exc()
            return False
    
    def down(self, volumes: bool = False) -> bool:
        """
        停止并删除容器
        
        Args:
            volumes: 是否同时删除卷
            
        Returns:
            bool: 是否成功
        """
        try:
            cmd = ["docker-compose", "down"]
            
            if volumes:
                cmd.append("-v")
            
            logger.info(f"执行命令: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                cwd=str(self.project_path),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.success("✅ 容器已停止并删除")
                return True
            else:
                logger.error(f"❌ 停止失败: {result.stderr}")
                return False
        
        except Exception as e:
            logger.error(f"❌ 停止失败: {e}")
            return False
    
    def _self_heal_build(self) -> bool:
        """
        自我修复：当构建失败时，尝试分析错误并修复
        
        Returns:
            bool: 是否成功修复并重新构建
        """
        logger.info("🔧 自我修复功能（需要 API 模式）")
        logger.warning("自我修复功能尚未实现，请手动检查 Dockerfile")
        return False


def run_init(
    project_path: str,
    output_dir: Optional[str] = None,
    overwrite: bool = False,
    environment: str = "production",
    verbose: bool = False
) -> bool:
    """
    便捷函数：运行 init 命令
    
    Args:
        project_path: 项目路径
        output_dir: 输出目录
        overwrite: 是否覆盖
        environment: 环境
        verbose: 详细日志
        
    Returns:
        bool: 是否成功
    """
    orchestrator = Orchestrator(project_path, verbose=verbose)
    return orchestrator.init(output_dir, overwrite, environment)


def run_build(
    project_path: str,
    no_cache: bool = False,
    pull: bool = True,
    verbose: bool = False
) -> bool:
    """
    便捷函数：运行 build 命令
    
    Args:
        project_path: 项目路径
        no_cache: 禁用缓存
        pull: 拉取最新镜像
        verbose: 详细日志
        
    Returns:
        bool: 是否成功
    """
    orchestrator = Orchestrator(project_path, verbose=verbose)
    return orchestrator.build(no_cache, pull)


def run_up(
    project_path: str,
    detach: bool = True,
    build: bool = False,
    environment: str = "production",
    verbose: bool = False
) -> bool:
    """
    便捷函数：运行 up 命令
    
    Args:
        project_path: 项目路径
        detach: 后台运行
        build: 先构建
        environment: 环境
        verbose: 详细日志
        
    Returns:
        bool: 是否成功
    """
    orchestrator = Orchestrator(project_path, verbose=verbose)
    return orchestrator.up(detach, build, environment)
