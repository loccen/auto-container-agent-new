"""
CLI 入口模块

提供 autocontainer 命令行工具的入口点。
"""

import typer
from typing import Optional
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from autocontainer import __version__
from autocontainer.core.orchestrator import Orchestrator
from autocontainer.utils.config import Config

# 创建 Typer 应用
app = typer.Typer(
    name="autocontainer",
    help="🐳 AutoContainer-Agent - 基于 LLM 的 Docker 配置自动生成工具",
    add_completion=False
)

console = Console()


def version_callback(value: bool):
    """显示版本信息"""
    if value:
        console.print(f"[bold cyan]AutoContainer-Agent[/bold cyan] version [green]{__version__}[/green]")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        None,
        "--version",
        "-v",
        help="显示版本信息",
        callback=version_callback,
        is_eager=True
    )
):
    """
    AutoContainer-Agent - 基于 LLM 的 Docker 配置自动生成工具
    
    支持自动分析项目并生成标准化的 Docker 配置文件。
    """
    pass


@app.command()
def init(
    project_path: str = typer.Argument(
        ".",
        help="项目路径（默认为当前目录）"
    ),
    output: Optional[str] = typer.Option(
        None,
        "--output",
        "-o",
        help="输出目录（默认为项目根目录）"
    ),
    overwrite: bool = typer.Option(
        False,
        "--overwrite",
        "-f",
        help="覆盖已存在的文件"
    ),
    environment: str = typer.Option(
        "production",
        "--env",
        "-e",
        help="环境类型 (dev, test, production)"
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        help="显示详细日志"
    )
):
    """
    初始化项目：扫描、分析并生成 Docker 配置文件
    
    示例：
      autocontainer init                    # 初始化当前目录
      autocontainer init ./my-project       # 初始化指定项目
      autocontainer init -f                 # 覆盖已存在的文件
      autocontainer init --env dev          # 生成开发环境配置
    """
    # 显示欢迎信息
    console.print(Panel.fit(
        "[bold cyan]🐳 AutoContainer-Agent[/bold cyan]\n"
        f"LLM 配置: [yellow]{Config.get_llm_info()}[/yellow]",
        title="欢迎",
        border_style="cyan"
    ))
    
    try:
        orchestrator = Orchestrator(project_path, verbose=verbose)
        success = orchestrator.init(output, overwrite, environment)
        
        if success:
            raise typer.Exit(0)
        else:
            raise typer.Exit(1)
    
    except Exception as e:
        console.print(f"[bold red]错误:[/bold red] {e}")
        if verbose:
            import traceback
            console.print(traceback.format_exc())
        raise typer.Exit(1)


@app.command()
def build(
    project_path: str = typer.Argument(
        ".",
        help="项目路径（默认为当前目录）"
    ),
    no_cache: bool = typer.Option(
        False,
        "--no-cache",
        help="禁用构建缓存"
    ),
    pull: bool = typer.Option(
        True,
        "--pull/--no-pull",
        help="拉取最新基础镜像"
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        help="显示详细日志"
    )
):
    """
    构建 Docker 镜像
    
    示例：
      autocontainer build                   # 构建当前项目
      autocontainer build ./my-project      # 构建指定项目
      autocontainer build --no-cache        # 禁用缓存构建
    """
    try:
        orchestrator = Orchestrator(project_path, verbose=verbose)
        success = orchestrator.build(no_cache, pull)
        
        if success:
            raise typer.Exit(0)
        else:
            raise typer.Exit(1)
    
    except Exception as e:
        console.print(f"[bold red]错误:[/bold red] {e}")
        if verbose:
            import traceback
            console.print(traceback.format_exc())
        raise typer.Exit(1)


@app.command()
def up(
    project_path: str = typer.Argument(
        ".",
        help="项目路径（默认为当前目录）"
    ),
    detach: bool = typer.Option(
        True,
        "--detach/--foreground",
        "-d",
        help="后台运行"
    ),
    build_first: bool = typer.Option(
        False,
        "--build",
        help="启动前先构建镜像"
    ),
    environment: str = typer.Option(
        "production",
        "--env",
        "-e",
        help="环境类型 (dev, test, production)"
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        help="显示详细日志"
    )
):
    """
    启动 Docker 容器
    
    示例：
      autocontainer up                      # 后台启动
      autocontainer up --foreground         # 前台启动
      autocontainer up --build              # 先构建再启动
      autocontainer up --env dev            # 启动开发环境
    """
    try:
        orchestrator = Orchestrator(project_path, verbose=verbose)
        success = orchestrator.up(detach, build_first, environment)
        
        if success:
            raise typer.Exit(0)
        else:
            raise typer.Exit(1)
    
    except Exception as e:
        console.print(f"[bold red]错误:[/bold red] {e}")
        if verbose:
            import traceback
            console.print(traceback.format_exc())
        raise typer.Exit(1)


@app.command()
def down(
    project_path: str = typer.Argument(
        ".",
        help="项目路径（默认为当前目录）"
    ),
    volumes: bool = typer.Option(
        False,
        "--volumes",
        "-v",
        help="同时删除卷"
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        help="显示详细日志"
    )
):
    """
    停止并删除 Docker 容器
    
    示例：
      autocontainer down                    # 停止容器
      autocontainer down --volumes          # 停止容器并删除卷
    """
    try:
        orchestrator = Orchestrator(project_path, verbose=verbose)
        success = orchestrator.down(volumes)
        
        if success:
            raise typer.Exit(0)
        else:
            raise typer.Exit(1)
    
    except Exception as e:
        console.print(f"[bold red]错误:[/bold red] {e}")
        if verbose:
            import traceback
            console.print(traceback.format_exc())
        raise typer.Exit(1)


@app.command()
def config(
    show_api_key: bool = typer.Option(
        False,
        "--show-key",
        help="显示 API 密钥（前后各显示 4 位）"
    )
):
    """
    显示当前配置信息
    """
    console.print("\n[bold cyan]AutoContainer-Agent 配置信息[/bold cyan]\n")
    
    console.print(f"版本: [green]{__version__}[/green]")
    console.print(f"LLM 模式: [yellow]{Config.LLM_MODE}[/yellow]")
    console.print(f"LLM 配置: [yellow]{Config.get_llm_info()}[/yellow]")
    
    if Config.is_api_mode():
        console.print(f"API Base: [blue]{Config.OPENAI_API_BASE}[/blue]")
        console.print(f"模型名称: [blue]{Config.OPENAI_MODEL_NAME}[/blue]")
        
        if Config.OPENAI_API_KEY:
            if show_api_key and len(Config.OPENAI_API_KEY) > 8:
                masked_key = f"{Config.OPENAI_API_KEY[:4]}...{Config.OPENAI_API_KEY[-4:]}"
                console.print(f"API Key: [dim]{masked_key}[/dim]")
            else:
                console.print(f"API Key: [dim]已配置 ✓[/dim]")
        else:
            console.print(f"API Key: [red]未配置 ✗[/red]")
        
        if Config.FALLBACK_API_KEY:
            console.print(f"备用 API: [green]已配置 ✓[/green]")
    
    console.print(f"\n日志级别: [yellow]{Config.LOG_LEVEL}[/yellow]")
    console.print(f"模板目录: [blue]{Config.get_templates_dir()}[/blue]")
    
    console.print("\n")


if __name__ == "__main__":
    app()
