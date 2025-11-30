# 示例 Python Flask 项目

这是一个用于测试 AutoContainer-Agent 的示例 Flask 应用。

## 功能特性

- ✅ Flask Web 框架
- ✅ Redis 集成
- ✅ 健康检查端点
- ✅ 访问计数器

## 端点

- `GET /` - 主页
- `GET /health` - 健康检查
- `GET /counter` - 访问计数器

## 环境变量

- `REDIS_HOST` - Redis 主机地址（默认: localhost）
- `REDIS_PORT` - Redis 端口（默认: 6379）

## 本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
python app.py
```

## 使用 AutoContainer

```bash
# 生成 Docker 配置
autocontainer init .

# 构建镜像
autocontainer build

# 启动开发环境
autocontainer up dev
```
