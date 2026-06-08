import psutil
from datetime import datetime
import sqlite3
DATABASE_PATH = "/home/ai-monitor/database/monitor.db"
def collect_server_metrics():
  c = psutil.cpu_percent(interval=1)
  m = psutil.virtual_memory()
  d = psutil.disk_usage("/")
  n = psutil.net_io_counters()
  conn = sqlite3.connect(DATABASE_PATH)
  cur = conn.cursor()
  cur.execute("INSERT INTO server_metrics (cpu_percent, memory_percent, memory_used_mb, disk_percent, disk_used_gb, network_bytes_sent,network_bytes_recv) VALUES (?, ?, ?, ?, ?, ?, ?)", (c, m.percent, m.used/1024/1024, d.percent, d.used/1024/1024/1024, n.bytes_sent,n.bytes_recv))
  conn.commit()
  conn.close()
  return {"timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "cpu_percent":c, "memory_percent": m.percent, "memory_used_mb": round(m.used/1024/1024,2), "disk_percent": d.percent,"disk_used_gb": round(d.used/1024/1024/1024,2)}
def get_latest_metrics():
  conn = sqlite3.connect(DATABASE_PATH)
  cur = conn.cursor()
  cur.execute("SELECT timestamp, cpu_percent, memory_percent, memory_used_mb, disk_percent, disk_used_gb FROM server_metrics ORDER BY timestamp DESC LIMIT 1")
  row = cur.fetchone()
  conn.close()
  if row:
    return {"timestamp": row[0], "cpu_percent": row[1], "memory_percent": row[2], "memory_used_mb": row[3], "disk_percent": row[4],"disk_used_gb": row[5]}
  return None
def get_metrics_history():
  return []
def get_metrics_history():
  try:
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    cur.execute("SELECT timestamp, cpu_percent, memory_percent, disk_percent FROM server_metrics ORDER BY timestamp DESC LIMIT 100")
    rows = cur.fetchall()
    conn.close()
    return [{"timestamp": r[0], "cpu": r[1], "memory": r[2], "disk": r[3]} for r in reversed(rows)]
  except:
    return []
def get_api_history():
  try:
    conn = sqlite3.connect("/tmp/one-api.db")
    cur = conn.cursor()
    cur.execute("SELECT strftime('%Y-%m-%d %H:%M', datetime(created_at, 'unixepoch','localtime')) as time, COUNT(*) as count FROM logs GROUP BY time ORDER BY time DESC LIMIT 100")
    rows = cur.fetchall()
    conn.close()
    return [{"time": r[0], "count": r[1]} for r in reversed(rows)]
  except:
    return []