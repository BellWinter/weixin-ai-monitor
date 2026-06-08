import sqlite3
ONE_API_DB = "/tmp/one-api.db"
def get_api_stats_summary():
  try:
    conn = sqlite3.connect(ONE_API_DB)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*), SUM(prompt_tokens), SUM(completion_tokens), AVG(elapsed_time) FROM logs")
    row = cur.fetchone()
    conn.close()
    total = row[0] or 0
    prompt = row[1] or 0
    comp = row[2] or 0
    avg_time = round(row[3] or 0)
    return {"total_calls": total, "success_rate": 100, "avg_response_time": avg_time, "total_tokens": prompt + comp}
  except:
    return {"total_calls": 0, "success_rate": 0, "avg_response_time": 0, "total_tokens": 0}
def get_model_stats():
  try:
    conn = sqlite3.connect(ONE_API_DB)
    cur = conn.cursor()
    cur.execute("SELECT model_name, COUNT(*), SUM(prompt_tokens + completion_tokens) FROM logs GROUP BY model_name ORDER BY COUNT(*) DESC")
    rows = cur.fetchall()
    conn.close()
    return [{"model": r[0], "count": r[1], "tokens": r[2] or 0} for r in rows]
  except:
    return []
def get_model_list():
  try:
    conn = sqlite3.connect(ONE_API_DB)
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT model_name FROM logs WHERE model_name != '' ORDER BY model_name")
    rows = cur.fetchall()
    conn.close()
    return [r[0] for r in rows]
  except:
    return []
def get_model_detail(model_name):
  try:
    conn = sqlite3.connect(ONE_API_DB)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*), SUM(prompt_tokens), SUM(completion_tokens), AVG(elapsed_time), SUM(quota) FROM logs WHERE model_name = ?", (model_name,))
    row = cur.fetchone()
    conn.close()
    if row:
      return {"model_name": model_name, "call_count": row[0] or 0, "prompt_tokens": row[1] or 0,"completion_tokens": row[2] or 0, "total_tokens": (row[1] or 0) + (row[2] or 0), "avg_response_time": round(row[3] or 0), "quota_used": row[4] or 0}
    return None
  except:
    return None
def get_all_model_stats():
  try:
    conn = sqlite3.connect(ONE_API_DB)
    cur = conn.cursor()
    cur.execute("SELECT model_name, COUNT(*), SUM(prompt_tokens + completion_tokens), AVG(elapsed_time) FROM logs WHERE model_name !=  GROUP BY model_name ORDER BY COUNT(*) DESC")
    rows = cur.fetchall()
    conn.close()
    return [{"name": r[0], "call_count": r[1], "total_tokens": r[2] or 0, "avg_response_time": round(r[3] or 0)} for r in rows]
  except:
    return []
