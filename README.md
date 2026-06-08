# AI Monitor - AI 智能助手监控系统

轻量级 AI 助手服务监控系统，支持服务器资源监控、API 调用统计、模型使用分析、数据趋势可视化。

## 功能特性

- 实时服务器资源监控（CPU、内存、磁盘）
- API 调用统计与分析
- 多模型使用统计与切换
- ECharts 数据趋势图表
- WebSocket 实时数据推送
- 微信机器人状态查询
- 定时数据清理与日志轮转
- systemd 服务管理与开机自启

## 环境要求

- Python 3.10+
- SQLite3
- One API（用于 API 管理）

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/ai-monitor.git
cd ai-monitor
```

### 2. 安装依赖

```bash
pip install flask flask-socketio psutil requests
```

### 3. 配置

```bash
cp config.example.py config.py
```

编辑 `config.py`，填入你的配置：

| 配置项 | 说明 |
|--------|------|
| SERVER_HOST | 监听地址，0.0.0.0 表示所有网卡 |
| SERVER_PORT | 监听端口 |
| DATABASE_PATH | SQLite 数据库路径 |
| ONE_API_URL | One API 服务地址 |
| ONE_API_TOKEN | One API 令牌 |

### 4. 初始化数据库

```bash
python3 database/init_db.py
```

### 5. 启动服务

```bash
python3 app.py
```

访问 `http://你的服务器IP:端口` 查看监控面板。

## 服务管理

### 设置开机自启

```bash
# 复制服务文件
cp systemd/ai-monitor.service /etc/systemd/system/

# 启用服务
systemctl daemon-reload
systemctl enable ai-monitor.service
systemctl start ai-monitor.service
```

### 常用命令

```bash
# 查看状态
systemctl status ai-monitor.service

# 重启服务
systemctl restart ai-monitor.service

# 查看日志
journalctl -u ai-monitor.service -f
```

## 目录结构

```
ai-monitor/
├── app.py                  # Flask 主应用
├── config.example.py       # 配置模板
├── cleanup.py              # 数据清理脚本
├── update_status.py        # 状态更新脚本
├── collectors/
│   ├── server_collector.py # 服务器数据采集
│   └── api_collector.py    # API 数据采集
├── templates/
│   └── dashboard.html      # 监控面板页面
├── database/
│   └── init_db.py          # 数据库初始化
├── wechat/
│   └── alert_sender.py     # 告警模块
└── systemd/
    └── *.service           # systemd 服务文件
```

## 技术栈

| 组件 | 技术 |
|------|------|
| 后端框架 | Flask + Flask-SocketIO |
| 数据库 | SQLite3 |
| 数据采集 | psutil |
| 图表库 | ECharts |
| 实时通信 | Socket.IO |
| 服务管理 | systemd |

## 许可证

MIT License
