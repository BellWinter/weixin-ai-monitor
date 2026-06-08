import sqlite3
import subprocess
from datetime import datetime
MONITOR_DB = "/home/ai-monitor/database/monitor.db"
ONE_API_DB = "/tmp/one-api.db"
STATUS_FILE = "/home/ai-monitor/server_status.txt"
def get_server_info():
  try:
    import psutil
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    return {"cpu": cpu, "mem_pct": mem.percent, "mem_used": round(mem.used/1024/1024), "mem_total": round(mem.total/1024/1024), "disk_pct": disk.percent, "disk_used": round(disk.used/1024/1024/1024), "disk_total": round(disk.total/1024/1024/1024)}
  except:
    return None
def get_api_stats():
  try:
    conn = sqlite3.connect(ONE_API_DB)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*), SUM(prompt_tokens), SUM(completion_tokens), AVG(elapsed_time) FROM logs")
    row = cur.fetchone()
    conn.close()
    return {"total": row[0] or 0, "tokens": (row[1] or 0) + (row[2] or 0), "avg_time": round(row[3] or 0)}
  except:
    return None
def get_model_stats():
  try:
    conn = sqlite3.connect(ONE_API_DB)
    cur = conn.cursor()
    cur.execute("SELECT model_name, COUNT(*) FROM logs WHERE model_name !=  GROUP BY model_name ORDER BY COUNT(*) DESC LIMIT 5")
    rows = cur.fetchall()
    conn.close()
    return [{"name": r[0], "count": r[1]} for r in rows]
  except:
    return []
def check_service(name):
  try:
    r = subprocess.run(["systemctl", "is-active", name], capture_output=True, text=True)
    return r.stdout.strip() == "active"
  except:
    return False
def update_status():
  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  s = get_server_info()
  a = get_api_stats()
  m = get_model_stats()
  lines = []
  lines.append("【服务器状态报告】")
  lines.append("时间: " + now)
  lines.append("")
  lines.append("【资源使用】")
  if s:
    lines.append("CPU: " + str(s["cpu"]) + "%")
    lines.append("内存: " + str(s["mem_pct"]) + "% (" + str(s["mem_used"]) + "MB / " + str(s["mem_total"]) + "MB)")
    lines.append("磁盘: " + str(s["disk_pct"]) + "% (" + str(s["disk_used"]) + "GB / " + str(s["disk_total"]) + "GB)")
  lines.append("")
  lines.append("【API调用】")
  if a:
    lines.append("内存: " + str(s["mem_pct"]) + "% (" + str(s["mem_used"]) + "MB / " + str(s["mem_total"]) + "MB)")
    lines.append("磁盘: " + str(s["disk_pct"]) + "% (" + str(s["disk_used"]) + "GB / " + str(s["disk_total"]) + "GB)")
  lines.append("")
  lines.append("【API调用】")
  if a:
    lines.append("总调用: " + str(a["total"]) + "次")
    lines.append("平均响应: " + str(a["avg_time"]) + "ms")
    lines.append("总Token: " + str(a["tokens"]))
  lines.append("")
  lines.append("【模型使用】")
  for i in m:
    lines.append(i["name"] + ": " + str(i["count"]) + "次")
  lines.append("")
  lines.append("【服务状态】")
  lines.append("One API: " + ("运行中" if check_service("docker") else "已停止"))
  lines.append("CowAgent: " + ("运行中" if check_service("cowagent.service") else "已停止"))
  lines.append("监控系统: " + ("运行中" if check_service("ai-monitor.service") else "已停止"))
  with open(STATUS_FILE, "w") as f:
    f.write("\n".join(lines))
  print("[" + now + "] 状态已更新")
if __name__ == "__main__":
  update_status()
