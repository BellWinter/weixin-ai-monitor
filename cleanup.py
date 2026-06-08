import sqlite3
import os
from datetime import datetime

MONITOR_DB = "/home/ai-monitor/database/monitor.db"
ONE_API_DB = "/tmp/one-api.db"

def cleanup_server_metrics(days=7):
  try:
    conn = sqlite3.connect(MONITOR_DB)
    cur = conn.cursor()
    cur.execute("DELETE FROM server_metrics WHERE timestamp < datetime('now', '-' || ? || 'days')", (str(days),))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    print(f"[{datetime.now()}] 清理 server_metrics: 删除 {deleted} 条记录")
  except Exception as e:
    print(f"[{datetime.now()}] 清理 server_metrics 失败: {e}")
  except Exception as e:
    print(f"[{datetime.now()}] 清理 server_metrics 失败: {e}")

def cleanup_alerts(days=90):
  try:
    conn = sqlite3.connect(MONITOR_DB)
    cur = conn.cursor()
    cur.execute("DELETE FROM alerts WHERE timestamp < datetime('now', '-' || ? || ' days')",(str(days),))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    print(f"[{datetime.now()}] 清理 alerts: 删除 {deleted} 条记录")
  except Exception as e:
    print(f"[{datetime.now()}] 清理 alerts 失败: {e}")

def vacuum_database():
  try:
    conn = sqlite3.connect(MONITOR_DB)
    conn.execute("VACUUM")
    conn.close()
    print(f"[{datetime.now()}] 数据库压缩完成")
  except Exception as e:
    print(f"[{datetime.now()}] 数据库压缩失败: {e}")

if __name__ == "__main__":
  print("=" * 50)
  print("开始清理数据...")
  cleanup_server_metrics(7)
  cleanup_alerts(90)
  vacuum_database()
  print("清理完成")
  print("=" * 50)
