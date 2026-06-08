#!/usr/bin/env python3
import os

# 创建目录
os.makedirs('/home/ai-monitor/collectors', exist_ok=True)
os.makedirs('/home/ai-monitor/database', exist_ok=True)
os.makedirs('/home/ai-monitor/templates', exist_ok=True)
os.makedirs('/home/ai-monitor/wechat', exist_ok=True)
os.makedirs('/home/ai-monitor/logs', exist_ok=True)

# server_collector.py
with open('/home/ai-monitor/collectors/server_collector.py', 'w') as f:
    f.write("""import psutil
import sqlite3
import time
from datetime import datetime

DATABASE_PATH = '/home/ai-monitor/database/monitor.db'

def collect_server_metrics():
 cpu_percent = psutil.cpu_percent(interval=1)
 memory = psutil.virtual_memory()
 disk = psutil.disk_usage('/')
 network = psutil.net_io_counters()
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("INSERT INTO server_metrics (cpu_percent, memory_percent, memory_used_mb, disk_percent, disk_used_gb,
network_bytes_sent, network_bytes_recv) VALUES (?, ?, ?, ?, ?, ?, ?)", (cpu_percent, memory.percent, memory.used /
1024 / 1024, disk.percent, disk.used / 1024 / 1024 / 1024, network.bytes_sent, network.bytes_recv))
 conn.commit()
 conn.close()
 return {'cpu_percent': cpu_percent, 'memory_percent': memory.percent, 'memory_used_mb': round(memory.used / 1024 /
1024, 2), 'disk_percent': disk.percent, 'disk_used_gb': round(disk.used / 1024 / 1024 / 1024, 2)}

def get_latest_metrics():
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("SELECT timestamp, cpu_percent, memory_percent, memory_used_mb, disk_percent, disk_used_gb FROM
server_metrics ORDER BY timestamp DESC LIMIT 1")
 row = cursor.fetchone()
 conn.close()
 if row:
  return {'timestamp': row[0], 'cpu_percent': row[1], 'memory_percent': row[2], 'memory_used_mb': row[3],
'disk_percent': row[4], 'disk_used_gb': row[5]}
 return None

def get_metrics_history(hours=24):
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("SELECT timestamp, cpu_percent, memory_percent, disk_percent FROM server_metrics WHERE timestamp >=
datetime('now', ?) ORDER BY timestamp ASC", (f'-{hours} hours',))
 rows = cursor.fetchall()
 conn.close()
 return [{'timestamp': row[0], 'cpu_percent': row[1], 'memory_percent': row[2], 'disk_percent': row[3]} for row in
rows]

if __name__ == '__main__':
 result = collect_server_metrics()
 print(f"采集完成: {result}")
""")

# api_collector.py
with open('/home/ai-monitor/collectors/api_collector.py', 'w') as f:
    f.write("""import requests
import sqlite3
from datetime import datetime

DATABASE_PATH = '/home/ai-monitor/database/monitor.db'
ONE_API_URL = 'http://localhost:3000'
ONE_API_TOKEN = 'sk-7Xp9FZ4f13tA6lcf20Ae36FcD117467dA5A887B7F99c81D8'

def get_api_stats_summary():
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("SELECT COUNT(*) as total, SUM(CASE WHEN status_code=200 THEN 1 ELSE 0 END) as success,
AVG(response_time_ms) as avg_time, SUM(total_tokens) as tokens, SUM(cost) as cost FROM api_calls WHERE timestamp >=
datetime('now', '-24 hours')")
 row = cursor.fetchone()
 conn.close()
 total = row[0] or 0
 success = row[1] or 0
 return {'total_calls': total, 'success_calls': success, 'error_calls': total - success, 'success_rate': round(success
/ total * 100, 2) if total > 0 else 0, 'avg_response_time': round(row[2] or 0, 2), 'total_tokens': row[3] or 0,
'total_cost': round(row[4] or 0, 4)}

def get_model_stats():
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("SELECT model, COUNT(*) as count, SUM(total_tokens) as tokens, SUM(cost) as cost FROM api_calls WHERE
timestamp >= datetime('now', '-24 hours') GROUP BY model ORDER BY count DESC")
 rows = cursor.fetchall()
 conn.close()
 return [{'model': row[0], 'count': row[1], 'tokens': row[2] or 0, 'cost': round(row[3] or 0, 4)} for row in rows]

if __name__ == '__main__':
 stats = get_api_stats_summary()
 print(f"API统计: {stats}")
""")

# alert_sender.py
with open('/home/ai-monitor/wechat/alert_sender.py', 'w') as f:
    f.write("""import sqlite3
from datetime import datetime

DATABASE_PATH = '/home/ai-monitor/database/monitor.db'

def check_alerts():
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("SELECT cpu_percent, memory_percent, disk_percent FROM server_metrics ORDER BY timestamp DESC LIMIT
1")
 row = cursor.fetchone()
 conn.close()
 alerts = []
 if row:
  cpu, memory, disk = row
  if cpu > 80:
   alerts.append({'type': 'CPU使用率过高', 'severity': 'warning', 'message': f'CPU使用率 {cpu}%, 超过阈值80%'})
  if memory > 85:
   alerts.append({'type': '内存使用率过高', 'severity': 'warning', 'message': f'内存使用率 {memory}%, 超过阈值85%'})
  if disk > 85:
   alerts.append({'type': '磁盘使用率过高', 'severity': 'warning', 'message': f'磁盘使用率 {disk}%, 超过阈值85%'})
 return alerts

def save_alert(alert):
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("INSERT INTO alerts (alert_type, severity, message) VALUES (?, ?, ?)", (alert['type'],
alert['severity'], alert['message']))
 conn.commit()
 conn.close()

def get_recent_alerts(limit=10):
 conn = sqlite3.connect(DATABASE_PATH)
 cursor = conn.cursor()
 cursor.execute("SELECT timestamp, alert_type, severity, message FROM alerts ORDER BY timestamp DESC LIMIT ?",
(limit,))
 rows = cursor.fetchall()
 conn.close()
 return [{'timestamp': row[0], 'type': row[1], 'severity': row[2], 'message': row[3]} for row in rows]

if __name__ == '__main__':
 alerts = check_alerts()
 for alert in alerts:
  print(f"[{alert['severity']}] {alert['type']}: {alert['message']}")
""")

# app.py
with open('/home/ai-monitor/app.py', 'w') as f:
    f.write("""from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import threading
import time
import sys
sys.path.insert(0, '/home/ai-monitor')
from collectors.server_collector import collect_server_metrics, get_latest_metrics, get_metrics_history
from collectors.api_collector import get_api_stats_summary, get_model_stats

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ai-monitor-secret-key-2026'
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def dashboard():
 return render_template('dashboard.html')

@app.route('/api/server')
def api_server():
 metrics = get_latest_metrics()
 return jsonify(metrics)

@app.route('/api/api-stats')
def api_stats():
 stats = get_api_stats_summary()
 return jsonify(stats)

@app.route('/api/model-stats')
def api_model_stats():
 stats = get_model_stats()
 return jsonify(stats)

def background_collector():
 while True:
  try:
   metrics = collect_server_metrics()
   socketio.emit('server_update', metrics)
  except Exception as e:
   print(f"采集错误: {e}")
  time.sleep(60)

if __name__ == '__main__':
 collector_thread = threading.Thread(target=background_collector, daemon=True)
 collector_thread.start()
 socketio.run(app, host='0.0.0.0', port=8088, debug=False)
""")

# dashboard.html
with open('/home/ai-monitor/templates/dashboard.html', 'w') as f:
    f.write("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI 助手监控面板</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.0/dist/echarts.min.js"></script>
<script src="https://cdn.socket.io/4.6.0/socket.io.min.js"></script>
<style>
body { background-color: #f5f5f5; }
.card { border: none; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.metric-card { text-align: center; padding: 20px; }
.metric-value { font-size: 2em; font-weight: bold; }
.metric-label { color: #666; }
</style>
</head>
<body>
<nav class="navbar navbar-dark bg-dark">
<div class="container">
<span class="navbar-brand">AI 助手监控面板</span>
</div>
</nav>
<div class="container mt-4">
<div class="row mb-4">
<div class="col-md-3">
<div class="card metric-card">
<div class="metric-value text-primary" id="cpu-value">--</div>
<div class="metric-label">CPU 使用率</div>
</div>
</div>
<div class="col-md-3">
<div class="card metric-card">
<div class="metric-value text-success" id="memory-value">--</div>
<div class="metric-label">内存使用率</div>
</div>
</div>
<div class="col-md-3">
<div class="card metric-card">
<div class="metric-value text-warning" id="disk-value">--</div>
<div class="metric-label">磁盘使用率</div>
</div>
</div>
<div class="col-md-3">
<div class="card metric-card">
<div class="metric-value text-info" id="api-calls">--</div>
<div class="metric-label">今日API调用</div>
</div>
</div>
</div>
<div class="row">
<div class="col-md-6">
<div class="card">
<div class="card-header">API 统计</div>
<div class="card-body" id="api-details"><p>加载中...</p></div>
</div>
</div>
<div class="col-md-6">
<div class="card">
<div class="card-header">模型使用</div>
<div class="card-body" id="model-stats"><p>加载中...</p></div>
</div>
</div>
</div>
</div>
<script>
var socket = io();
function updateMetrics(data) {
 document.getElementById('cpu-value').textContent = data.cpu_percent + '%';
 document.getElementById('memory-value').textContent = data.memory_percent + '%';
 document.getElementById('disk-value').textContent = data.disk_percent + '%';
}
socket.on('server_update', function(data) { updateMetrics(data); });
fetch('/api/server').then(r => r.json()).then(data => { if (data) updateMetrics(data); });
fetch('/api/api-stats').then(r => r.json()).then(data => {
 document.getElementById('api-calls').textContent = data.total_calls;
 document.getElementById('api-details').innerHTML = '<p>成功率: ' + data.success_rate + '%</p><p>平均响应: ' +
data.avg_response_time + 'ms</p><p>总Token: ' + data.total_tokens + '</p>';
});
fetch('/api/model-stats').then(r => r.json()).then(data => {
 var html = '<ul class="list-group">';
 data.forEach(function(item) { html += '<li class="list-group-item">' + item.model + ': ' + item.count + ' 次</li>';
});
 html += '</ul>';
 document.getElementById('model-stats').innerHTML = html;
});
</script>
</body>
</html>
""")

print("所有文件创建完成！")
