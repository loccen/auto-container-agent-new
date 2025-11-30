"""
Generator 模块 - Docker 配置文件生成器

负责基于项目元数据渲染 Docker 相关配置文件。
"""

from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import jinja2
from loguru import logger

from autocontainer.utils.config import Config
from autocontainer.core.analyzer import ProjectMetadata


@dataclass
class GeneratorConfig:
    """生成器配置"""
    
    output_dir: Path  # 输出目录
    overwrite: bool = False  # 是否覆盖已存在的文件
    environment: str = "production"  # 环境 (dev, test, production)
    use_slim_image: bool = True  # 是否使用 slim 镜像
    enable_health_check: bool = True  # 是否启用健康检查


class TemplateGenerator:
    """模板生成器"""
    
    # 语言到基础镜像的映射
    BASE_IMAGE_MAP = {
        "python": "python",
        "javascript": "node",
        "nodejs": "node",
        "java": "openjdk",
        "go": "golang",
        "php": "php",
        "ruby": "ruby",
        "rust": "rust",
    }
    
    # 语言到默认端口的映射
    DEFAULT_PORT_MAP = {
        "python": 5000,
        "javascript": 3000,
        "nodejs": 3000,
        "java": 8080,
        "go": 8080,
        "php": 80,
        "ruby": 3000,
    }
    
    def __init__(self, config: GeneratorConfig):
        """
        初始化模板生成器
        
        Args:
            config: 生成器配置
        """
        self.config = config
        
        # 初始化 Jinja2 环境
        templates_dir = Config.get_templates_dir()
        self.jinja_env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(str(templates_dir)),
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True
        )
        
        logger.info(f"模板目录: {templates_dir}")
        logger.info(f"输出目录: {self.config.output_dir}")
    
    def _get_base_image(self, language: str) -> str:
        """
        获取基础镜像名称
        
        Args:
            language: 编程语言
            
        Returns:
            str: 基础镜像名称
        """
        return self.BASE_IMAGE_MAP.get(language.lower(), "ubuntu")
    
    def _build_dockerfile_context(self, metadata: ProjectMetadata) -> Dict[str, Any]:
        """
        构建 Dockerfile 模板上下文
        
        Args:
            metadata: 项目元数据
            
        Returns:
            Dict: 模板上下文
        """
        language = metadata.language.lower()
        base_image = self._get_base_image(language)
        
        # 根据语言确定依赖文件和安装命令
        dependency_files = []
        install_commands = []
        build_commands = []
        copy_from_builder = []
        
        if language == "python":
            dependency_files = ["requirements.txt"]
            install_commands = [
                "pip install --no-cache-dir --upgrade pip",
                "pip install --no-cache-dir -r requirements.txt"
            ]
        
        elif language in ["javascript", "nodejs"]:
            dependency_files = ["package.json", "package-lock.json"]
            install_commands = ["npm ci --only=production"]
            copy_from_builder = [
                ("/app/node_modules", "/app/node_modules"),
                ("/app/package*.json", "/app/")
            ]
        
        elif language == "java":
            if "maven" in metadata.build_tool.lower():
                dependency_files = ["pom.xml"]
                install_commands = ["apt-get update && apt-get install -y maven"]
                build_commands = ["mvn clean package -DskipTests"]
                copy_from_builder = [("/app/target/*.jar", "/app/app.jar")]
            elif "gradle" in metadata.build_tool.lower():
                dependency_files = ["build.gradle", "settings.gradle"]
                install_commands = ["apt-get update && apt-get install -y gradle"]
                build_commands = ["gradle build -x test"]
                copy_from_builder = [("/app/build/libs/*.jar", "/app/app.jar")]
        
        elif language == "go":
            dependency_files = ["go.mod", "go.sum"]
            install_commands = ["go mod download"]
            build_commands = ["go build -o /app/main ."]
            copy_from_builder = [("/app/main", "/app/main")]
        
        # 生成健康检查命令
        health_check = None
        if self.config.enable_health_check and metadata.ports:
            port = metadata.ports[0]
            if language == "python":
                health_check = f"curl -f http://localhost:{port}/health || exit 1"
            elif language in ["javascript", "nodejs"]:
                health_check = f"curl -f http://localhost:{port}/health || exit 1"
            elif language == "java":
                health_check = f"curl -f http://localhost:{port}/actuator/health || exit 1"
        
        # 格式化入口命令
        entry_command = self._format_entry_command(metadata.entry_command)
        
        return {
            "base_image": base_image,
            "language": language,
            "language_version": metadata.language_version,
            "dependency_files": dependency_files,
            "install_commands": install_commands,
            "build_commands": build_commands,
            "copy_from_builder": copy_from_builder,
            "use_slim": self.config.use_slim_image and language in ["python", "nodejs"],
            "ports": metadata.ports or [self.DEFAULT_PORT_MAP.get(language, 8080)],
            "health_check": health_check,
            "entry_command": entry_command
        }
    
    def _format_entry_command(self, command: str) -> str:
        """
        格式化入口命令为 JSON 数组格式
        
        Args:
            command: 原始命令字符串
            
        Returns:
            str: 格式化后的命令
        """
        # 将 "python app.py" 转换为 ["python", "app.py"]
        parts = command.split()
        return str(parts)
    
    def _build_compose_context(self, metadata: ProjectMetadata) -> Dict[str, Any]:
        """
        构建 docker-compose.yml 模板上下文
        
        Args:
            metadata: 项目元数据
            
        Returns:
            Dict: 模板上下文
        """
        # 服务名称（从项目路径提取）
        service_name = Path(metadata.language).stem or "app"
        
        # 端口映射
        ports = []
        if metadata.ports:
            for port in metadata.ports:
                ports.append(f"{port}:{port}")
        else:
            default_port = self.DEFAULT_PORT_MAP.get(metadata.language.lower(), 8080)
            ports.append(f"{default_port}:{default_port}")
        
        # 外部服务配置
        external_services = []
        depends_on = []
        
        for svc in metadata.external_services:
            svc_type = svc.get("type", "").lower()
            svc_version = svc.get("version", "latest")
            
            if svc_type == "redis":
                external_services.append({
                    "name": "redis",
                    "image": "redis",
                    "version": svc_version,
                    "ports": ["6379:6379"] if self.config.environment == "dev" else [],
                    "volumes": ["redis-data:/data"]
                })
                depends_on.append("redis")
            
            elif svc_type in ["mysql", "mariadb"]:
                external_services.append({
                    "name": "mysql",
                    "image": "mysql",
                    "version": svc_version,
                    "ports": ["3306:3306"] if self.config.environment == "dev" else [],
                    "environment": {
                        "MYSQL_ROOT_PASSWORD": "${MYSQL_ROOT_PASSWORD:-rootpass}",
                        "MYSQL_DATABASE": "${MYSQL_DATABASE:-appdb}"
                    },
                    "volumes": ["mysql-data:/var/lib/mysql"]
                })
                depends_on.append("mysql")
            
            elif svc_type == "postgresql":
                external_services.append({
                    "name": "postgres",
                    "image": "postgres",
                    "version": svc_version,
                    "ports": ["5432:5432"] if self.config.environment == "dev" else [],
                    "environment": {
                        "POSTGRES_PASSWORD": "${POSTGRES_PASSWORD:-postgres}",
                        "POSTGRES_DB": "${POSTGRES_DB:-appdb}"
                    },
                    "volumes": ["postgres-data:/var/lib/postgresql/data"]
                })
                depends_on.append("postgres")
            
            elif svc_type == "mongodb":
                external_services.append({
                    "name": "mongodb",
                    "image": "mongo",
                    "version": svc_version,
                    "ports": ["27017:27017"] if self.config.environment == "dev" else [],
                    "volumes": ["mongodb-data:/data/db"]
                })
                depends_on.append("mongodb")
        
        # 收集所有命名卷
        named_volumes = []
        for svc in external_services:
            for vol in svc.get("volumes", []):
                if ":" in vol:
                    vol_name = vol.split(":")[0]
                    if not vol_name.startswith(".") and not vol_name.startswith("/"):
                        named_volumes.append(vol_name)
        
        return {
            "service_name": service_name,
            "build_target": self.config.environment,
            "restart_policy": "unless-stopped",
            "ports": ports,
            "environment_variables": metadata.environment_variables,
            "env_file": ".env",
            "volumes": ["./:/app"] if self.config.environment == "dev" else [],
            "depends_on": depends_on,
            "networks": ["app-network"],
            "external_services": external_services,
            "named_volumes": list(set(named_volumes))
        }
    
    def generate_dockerfile(self, metadata: ProjectMetadata) -> str:
        """
        生成 Dockerfile
        
        Args:
            metadata: 项目元数据
            
        Returns:
            str: 生成的 Dockerfile 内容
        """
        template = self.jinja_env.get_template("Dockerfile.j2")
        context = self._build_dockerfile_context(metadata)
        content = template.render(**context)
        
        logger.info("生成 Dockerfile")
        return content
    
    def generate_docker_compose(self, metadata: ProjectMetadata) -> str:
        """
        生成 docker-compose.yml
        
        Args:
            metadata: 项目元数据
            
        Returns:
            str: 生成的 docker-compose.yml 内容
        """
        template = self.jinja_env.get_template("docker-compose.yml.j2")
        context = self._build_compose_context(metadata)
        content = template.render(**context)
        
        logger.info("生成 docker-compose.yml")
        return content
    
    def generate_dockerignore(self) -> str:
        """
        生成 .dockerignore
        
        Returns:
            str: 生成的 .dockerignore 内容
        """
        template = self.jinja_env.get_template("dockerignore.j2")
        content = template.render()
        
        logger.info("生成 .dockerignore")
        return content
    
    def generate_devcontainer(self, metadata: ProjectMetadata, project_name: str) -> str:
        """
        生成 .devcontainer.json
        
        Args:
            metadata: 项目元数据
            project_name: 项目名称
            
        Returns:
            str: 生成的 .devcontainer.json 内容
        """
        template = self.jinja_env.get_template("devcontainer.json.j2")
        
        # 确定 post-create 命令
        post_create_command = ""
        if metadata.language.lower() == "python":
            post_create_command = "pip install -r requirements.txt"
        elif metadata.language.lower() in ["javascript", "nodejs"]:
            post_create_command = "npm install"
        
        context = {
            "project_name": project_name,
            "service_name": "app",
            "language": metadata.language.lower(),
            "language_version": metadata.language_version,
            "ports": metadata.ports or [self.DEFAULT_PORT_MAP.get(metadata.language.lower(), 8080)],
            "post_create_command": post_create_command
        }
        
        content = template.render(**context)
        logger.info("生成 .devcontainer.json")
        return content
    
    def generate_all(self, metadata: ProjectMetadata, project_name: str) -> Dict[str, str]:
        """
        生成所有配置文件
        
        Args:
            metadata: 项目元数据
            project_name: 项目名称
            
        Returns:
            Dict[str, str]: 文件名到内容的映射
        """
        logger.info("开始生成 Docker 配置文件...")
        
        files = {
            "Dockerfile": self.generate_dockerfile(metadata),
            "docker-compose.yml": self.generate_docker_compose(metadata),
            ".dockerignore": self.generate_dockerignore(),
            ".devcontainer/devcontainer.json": self.generate_devcontainer(metadata, project_name)
        }
        
        logger.success(f"成功生成 {len(files)} 个配置文件")
        return files
    
    def write_files(self, files: Dict[str, str]) -> None:
        """
        将生成的文件写入磁盘
        
        Args:
            files: 文件名到内容的映射
        """
        for filename, content in files.items():
            filepath = self.config.output_dir / filename
            
            # 检查文件是否存在
            if filepath.exists() and not self.config.overwrite:
                logger.warning(f"文件已存在，跳过: {filepath}")
                continue
            
            # 创建父目录
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            # 写入文件
            filepath.write_text(content, encoding="utf-8")
            logger.info(f"写入文件: {filepath}")
        
        logger.success(f"所有文件已写入到: {self.config.output_dir}")


def generate_docker_configs(
    metadata: ProjectMetadata,
    output_dir: str,
    project_name: str,
    overwrite: bool = False,
    environment: str = "production"
) -> Dict[str, str]:
    """
    便捷函数：生成 Docker 配置文件
    
    Args:
        metadata: 项目元数据
        output_dir: 输出目录
        project_name: 项目名称
        overwrite: 是否覆盖已存在的文件
        environment: 环境 (dev, test, production)
        
    Returns:
        Dict[str, str]: 文件名到内容的映射
    """
    config = GeneratorConfig(
        output_dir=Path(output_dir),
        overwrite=overwrite,
        environment=environment
    )
    
    generator = TemplateGenerator(config)
    files = generator.generate_all(metadata, project_name)
    generator.write_files(files)
    
    return files
