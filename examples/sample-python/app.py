# 示例 Python Flask 项目

from flask import Flask, jsonify
import redis
import os

app = Flask(__name__)

# Redis 配置
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))

redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


@app.route('/')
def hello():
    """主页"""
    return jsonify({
        'message': 'Hello from AutoContainer Sample App!',
        'status': 'running'
    })


@app.route('/health')
def health():
    """健康检查"""
    try:
        redis_client.ping()
        redis_status = 'connected'
    except:
        redis_status = 'disconnected'
    
    return jsonify({
        'status': 'healthy',
        'redis': redis_status
    })


@app.route('/counter')
def counter():
    """计数器（使用 Redis）"""
    count = redis_client.incr('visit_counter')
    return jsonify({
        'visits': count
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
