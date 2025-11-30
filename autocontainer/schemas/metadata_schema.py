"""
JSON Schema 定义

定义 LLM 返回的元数据结构。
"""

# 项目元数据 JSON Schema
PROJECT_METADATA_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": [
        "language",
        "language_version",
        "build_tool",
        "dependencies",
        "entry_command",
        "ports",
        "external_services",
        "environment_variables"
    ],
    "properties": {
        "language": {
            "type": "string",
            "description": "主要编程语言",
            "examples": ["python", "javascript", "java", "go", "php", "ruby"]
        },
        "language_version": {
            "type": "string",
            "description": "语言版本",
            "examples": ["3.11", "18", "17", "1.21"]
        },
        "build_tool": {
            "type": "string",
            "description": "构建工具",
            "examples": ["pip", "npm", "yarn", "maven", "gradle", "go"]
        },
        "dependencies": {
            "type": "array",
            "description": "依赖列表",
            "items": {
                "type": "object",
                "required": ["name"],
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "依赖名称"
                    },
                    "version": {
                        "type": "string",
                        "description": "依赖版本（可选）"
                    }
                }
            }
        },
        "entry_command": {
            "type": "string",
            "description": "启动命令",
            "examples": ["python app.py", "npm start", "java -jar app.jar"]
        },
        "ports": {
            "type": "array",
            "description": "监听端口列表",
            "items": {
                "type": "integer",
                "minimum": 1,
                "maximum": 65535
            }
        },
        "external_services": {
            "type": "array",
            "description": "外部服务依赖",
            "items": {
                "type": "object",
                "required": ["type"],
                "properties": {
                    "type": {
                        "type": "string",
                        "description": "服务类型",
                        "examples": ["redis", "mysql", "postgresql", "mongodb"]
                    },
                    "version": {
                        "type": "string",
                        "description": "服务版本（可选）"
                    }
                }
            }
        },
        "environment_variables": {
            "type": "array",
            "description": "需要的环境变量列表",
            "items": {
                "type": "string"
            }
        }
    }
}
