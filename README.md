# AutoContainer-Agent 🐳

> **基于 LLM 的 Docker 环境自动化生成工具**

一个智能的 CLI 工具，能够分析任意软件项目源码并自动生成标准化的 Docker 开发、测试、生产环境配置，实现"源码即交付"。

## ✨ 核心特性

- 🔍 **智能项目分析**: 自动识别项目类型、语言版本、依赖和外部服务
- 🤖 **LLM 驱动**: 利用 Gemini/OpenAI 进行深度代码分析
- 📦 **一键生成配置**: 自动生成优化的 Dockerfile、docker-compose.yml 等配置
- 🔧 **自我修复**: 构建失败时自动分析并修正问题
- 🎯 **最佳实践**: 遵循 Docker 多阶段构建、安全性等最佳实践

## 🏗️ 项目架构

AutoContainer-Agent 由四个核心模块组成:

```
┌─────────────┐
│ Orchestrator│  ← CLI 入口,命令编排
└──────┬──────┘
       │
   ┌───┴───┐
   ▼       ▼       ▼
┌────────┐ ┌─────────┐ ┌──────────┐
│Scanner │ │Analyzer │ │Generator │
└────────┘ └─────────┘ └──────────┘
上下文提取  AI 分析    模板渲染
```

### 模块说明

1. **Scanner (上下文提取器)**: 遍历项目,提取关键配置文件和上下文信息
2. **Analyzer (AI 分析大脑)**: 与 LLM 交互,分析项目并返回结构化元数据
3. **Generator (模板渲染引擎)**: 基于元数据渲染 Docker 配置文件
4. **Orchestrator (编排执行器)**: CLI 命令实现和执行流程控制

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/autocontainer/autocontainer-agent.git
cd autocontainer-agent

# 安装依赖
pip install -r requirements.txt

# 或使用 pip 直接安装
pip install autocontainer-agent
```

### 配置

1. 复制环境变量示例文件:
```bash
cp .env.example .env
```

2. 编辑 `.env` 文件,添加你的 API 密钥:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
DEFAULT_LLM_PROVIDER=gemini
```

### 使用示例

```bash
# 1. 初始化项目（扫描、分析、生成配置）
autocontainer init

# 2. 构建 Docker 镜像
autocontainer build

# 3. 启动容器
autocontainer up

# 4. 停止容器
autocontainer down
```

### CLI 命令

```bash
autocontainer init [PROJECT_PATH]    # 初始化并生成 Docker 配置
autocontainer build                  # 构建 Docker 镜像
autocontainer up                     # 启动 Docker 容器
autocontainer down                   # 停止容器
autocontainer config                 # 显示配置信息
```

### 完整示例

```bash
# 初始化示例项目
cd examples/sample-python
autocontainer init -f

# 构建并启动
autocontainer build
autocontainer up

# 访问应用
curl http://localhost:5000

# 停止
autocontainer down
```

## 📋 支持的项目类型

- ✅ Python (Flask, Django, FastAPI)
- ✅ Node.js (Express, Next.js, Nest.js)
- ✅ Java (Spring Boot, Maven, Gradle)
- ✅ Go (标准项目结构)
- ⏳ PHP (Composer)
- ⏳ Ruby (Rails, Bundler)
- ⏳ Rust (Cargo)

## 🛠️ 开发指南

### 项目结构

```
autocontainer/
├── autocontainer/           # 主包
│   ├── core/               # 核心模块
│   │   ├── scanner.py      # Scanner 模块
│   │   ├── analyzer.py     # Analyzer 模块
│   │   ├── generator.py    # Generator 模块
│   │   └── orchestrator.py # Orchestrator 模块
│   ├── utils/              # 工具模块
│   ├── templates/          # Jinja2 模板库
│   └── schemas/            # JSON Schema 定义
├── tests/                  # 测试目录
└── examples/               # 示例项目
```

### 运行测试

```bash
# 运行所有测试
pytest tests/ -v --cov=autocontainer

# 运行特定模块测试
pytest tests/test_scanner.py -v
```

### 代码规范

```bash
# 代码格式化
black autocontainer/

# 代码检查
flake8 autocontainer/
mypy autocontainer/
```

## 📚 文档

- [架构设计](docs/architecture.md)
- [使用指南](docs/usage.md)
- [API 文档](docs/api.md)

## 🤝 贡献

欢迎贡献! 请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- 感谢 Google Gemini 和 OpenAI 提供强大的 LLM 能力
- 灵感来源于 Docker 最佳实践和云原生理念

## 📮 联系方式

- 问题反馈: [GitHub Issues](https://github.com/autocontainer/autocontainer-agent/issues)
- 讨论交流: [GitHub Discussions](https://github.com/autocontainer/autocontainer-agent/discussions)

---

**注意**: 本项目目前处于早期开发阶段,API 可能会发生变化。
