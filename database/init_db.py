import sqlite3
import os

DATABASE_PATH = '/home/ai-monitor/database/monitor.db'

def init_db():
  os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
  conn = sqlite3.connect(DATABASE_PATH)
  cursor = conn.cursor()

  cursor.execute('''
      CREATE TABLE IF NOT EXISTS server_metrics (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
          cpu_percent FLOAT,
          memory_percent FLOAT,
          memory_used_mb FLOAT,
          disk_percent FLOAT,
          disk_used_gb FLOAT,
          network_bytes_sent BIGINT,
          network_bytes_recv BIGINT
      )
  ''')

  cursor.execute('''
      CREATE TABLE IF NOT EXISTS api_calls (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
          model VARCHAR(50),
          status_code INTEGER,
          response_time_ms INTEGER,
          prompt_tokens INTEGER,
          completion_tokens INTEGER,
          total_tokens INTEGER,
          cost FLOAT
      )
  ''')
  cursor.execute('''
      CREATE TABLE IF NOT EXISTS alerts (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
          alert_type VARCHAR(50),
          severity VARCHAR(20),
          message TEXT,
          notified BOOLEAN DEFAULT 0
      )
  ''')

  conn.commit()
  conn.close()
  print("数据库初始化完成")

if __name__ == '__main__':
  init_db()
