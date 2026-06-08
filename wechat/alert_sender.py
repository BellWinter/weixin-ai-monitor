import sqlite3
DATABASE_PATH = "/home/ai-monitor/database/monitor.db"
def check_alerts():
  conn = sqlite3.connect(DATABASE_PATH)
  cur = conn.cursor()
  cur.execute("SELECT cpu_percent, memory_percent, disk_percent FROM server_metrics ORDER BY timestamp DESC LIMIT 1")
  row = cur.fetchone()
  conn.close()
  alerts = []
  if row:
    cpu, memory, disk = row
    if cpu > 80:
      alerts.append({"type": "CPU", "message": str(cpu)})
    if memory > 85:
      alerts.append({"type": "MEM", "message": str(memory)})
    if disk > 85:
      alerts.append({"type": "DISK", "message": str(disk)})
  return alerts
def save_alert(a):
  pass
def get_recent_alerts(n=10):
  return []
