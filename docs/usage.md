# AutoContainer CLI 使用指南

## 安装

### 方式一：从源码安装（开发模式）

```bash
git clone <repository>
cd autocontainer-agent-new
pip install -e .
```

### 方式二：使用虚拟环境

```bash
cd autocontainer-agent-new
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 配置

### 1. 创建配置文件

```bash
cp .env.example .env
```

### 2. 编辑 `.env` 文件

#### 使用 API 自动化模式

```bash
# 选择工作模式
LLM_MODE=api

# 配置 API（以 DeepSeek 为例）
OPENAI_API_BASE=https://api.deepseek.com/v1
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
OPENAI_MODEL_NAME=deepseek-chat
```

#### 使用手动模式（无需 API 密钥）

```bash
LLM_MODE=manual
```

### 3. 查看配置

```bash
autocontainer config
```

## 命令使用

### `autocontainer init` - 初始化项目

扫描项目、分析并生成 Docker 配置文件。

**基本用法**：
```bash
# 初始化当前目录
autocontainer init

# 初始化指定项目
autocontainer init /path/to/project

# 覆盖已存在的文件
autocontainer init -f

# 生成开发环境配置
autocontainer init --env dev
```

**选项**：
- `-o, --output DIR`: 输出目录（默认为项目根目录）
- `-f, --overwrite`: 覆盖已存在的文件
- `-e, --env ENV`: 环境类型 (dev, test, production)
- `--verbose`: 显示详细日志

**示例**：
```bash
# 初始化示例项目
cd examples/sample-python
autocontainer init -f

# 查看生成的文件
ls -la
# Dockerfile
# docker-compose.yml
# .dockerignore
# .devcontainer/devcontainer.json
```

---

### `autocontainer build` - 构建镜像

构建 Docker 镜像。

**基本用法**：
```bash
# 构建当前项目
autocontainer build

# 构建指定项目
autocontainer build /path/to/project

# 禁用缓存构建
autocontainer build --no-cache
```

**选项**：
- `--no-cache`: 禁用构建缓存
- `--pull/--no-pull`: 是否拉取最新基础镜像（默认拉取）
- `--verbose`: 显示详细日志

**示例**：
```bash
# 构建示例项目
cd examples/sample-python
autocontainer build

# 查看构建的镜像
docker images | grep sample-python
```

---

### `autocontainer up` - 启动容器

启动 Docker 容器。

**基本用法**：
```bash
# 后台启动
autocontainer up

# 前台启动
autocontainer up --foreground

# 先构建再启动
autocontainer up --build

# 启动开发环境
autocontainer up --env dev
```

**选项**：
- `-d, --detach/--foreground`: 后台运行（默认后台）
- `--build`: 启动前先构建镜像
- `-e, --env ENV`: 环境类型 (dev, test, production)
- `--verbose`: 显示详细日志

**示例**：
```bash
# 启动示例项目
cd examples/sample-python
autocontainer up

# 查看运行的容器
docker ps

# 查看日志
docker-compose logs -f

# 访问应用
curl http://localhost:5000
```

---

### `autocontainer down` - 停止容器

停止并删除 Docker 容器。

**基本用法**：
```bash
# 停止容器
autocontainer down

# 停止容器并删除卷
autocontainer down --volumes
```

**选项**：
- `-v, --volumes`: 同时删除卷
- `--verbose`: 显示详细日志

**示例**：
```bash
# 停止示例项目
cd examples/sample-python
autocontainer down

# 完全清理（包括卷）
autocontainer down --volumes
```

---

### `autocontainer config` - 显示配置

显示当前配置信息。

**基本用法**：
```bash
# 显示配置
autocontainer config

# 显示 API 密钥（部分）
autocontainer config --show-key
```

---

## 完整工作流示例

### 1. 新项目快速开始

```bash
# 1. 进入项目目录
cd /path/to/your/project

# 2. 初始化 Docker 配置
autocontainer init

# 3. 构建镜像
autocontainer build

# 4. 启动容器
autocontainer up

# 5. 测试应用
curl http://localhost:<port>

# 6. 停止容器
autocontainer down
```

### 2. 开发环境工作流

```bash
# 生成开发环境配置
autocontainer init --env dev -f

# 启动开发环境（前台运行，便于查看日志）
autocontainer up --foreground --env dev
```

### 3. 生产环境工作流

```bash
# 生成生产环境配置
autocontainer init --env production -f

# 禁用缓存构建（确保最新）
autocontainer build --no-cache

# 后台启动
autocontainer up -d
```

---

## 使用 Python 模块方式运行

如果未安装为命令，可以使用 Python 模块方式：

```bash
# 查看帮助
python -m autocontainer.cli --help

# 运行命令
python -m autocontainer.cli init
python -m autocontainer.cli build
python -m autocontainer.cli up
```

---

## 常见问题

### 1. 找不到 autocontainer 命令

**解决方案**：
```bash
# 使用 Python 模块方式
python -m autocontainer.cli <command>

# 或安装为可执行命令
pip install -e .
```

### 2. Docker 未安装

**错误信息**：`Docker 未安装或不在 PATH 中`

**解决方案**：
- 安装 Docker: https://docs.docker.com/get-docker/
- 安装 Docker Compose: https://docs.docker.com/compose/install/

### 3. API 密钥未配置

**错误信息**：`未配置 OPENAI_API_KEY`

**解决方案**：
```bash
# 方式一：使用 API 模式
cp .env.example .env
# 编辑 .env，设置 API 密钥

# 方式二：使用手动模式
echo "LLM_MODE=manual" > .env
```

### 4. 生成的配置不正确

**解决方案**：
```bash
# 查看详细日志
autocontainer init --verbose

# 覆盖重新生成
autocontainer init -f

# 手动调整生成的文件
```

---

## 高级用法

### 使用自定义输出目录

```bash
autocontainer init --output /path/to/output
```

### 使用备用 API

在 `.env` 中配置：
```bash
# 主 API
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_API_KEY=sk-main-key
OPENAI_MODEL_NAME=gpt-4

# 备用 API（主 API 失败时自动切换）
FALLBACK_API_BASE=https://api.deepseek.com/v1
FALLBACK_API_KEY=sk-fallback-key
FALLBACK_MODEL_NAME=deepseek-chat
```

### 查看生成的配置文件

```bash
# Dockerfile
cat Dockerfile

# docker-compose.yml
cat docker-compose.yml

# .dockerignore
cat .dockerignore

# .devcontainer.json
cat .devcontainer/devcontainer.json
```

---

## 演示脚本

项目提供了三个演示脚本：

1. **Scanner 演示**：
   ```bash
   python demo_scanner.py
   ```

2. **Analyzer 演示**：
   ```bash
   python demo_analyzer.py
   ```

3. **完整工作流演示**：
   ```bash
   python demo_full_workflow.py
   ```

---

## 更多信息

- 项目主页: [README.md](../README.md)
- 架构设计: [architecture.md](architecture.md)
- 问题反馈: [GitHub Issues](https://github.com/autocontainer/autocontainer-agent/issues)
