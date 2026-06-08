from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import threading
import time
import sys
sys.path.insert(0, "/home/ai-monitor")
from collectors.server_collector import collect_server_metrics, get_latest_metrics, get_metrics_history,get_api_history
from collectors.api_collector import get_api_stats_summary, get_model_stats, get_model_list,get_model_detail, get_all_model_stats

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route("/")
def dashboard():
  return render_template("dashboard.html")

@app.route("/api/server")
def api_server():
  return jsonify(get_latest_metrics())

@app.route("/api/api-stats")
def api_stats():
  return jsonify(get_api_stats_summary())

@app.route("/api/model-stats")
def api_model_stats():
  return jsonify(get_model_stats())

@app.route("/api/models")
def api_models():
  return jsonify(get_model_list())

@app.route("/api/model/<name>")
def api_model_detail(name):
  return jsonify(get_model_detail(name))

@app.route("/api/models/stats")
def api_models_stats():
  return jsonify(get_all_model_stats())

def bg():
  while True:
    try:
      m = collect_server_metrics()
      socketio.emit("server_update", m)
      socketio.emit("api_update", get_api_stats_summary())
    except:
      pass
    time.sleep(10)

@app.route("/api/history")
def api_history():
  return jsonify(get_metrics_history())

@app.route("/api/api-history")
def api_api_history():
  return jsonify(get_api_history())

if __name__ == "__main__":
  threading.Thread(target=bg, daemon=True).start()
  socketio.run(app, host="0.0.0.0", port=8088, allow_unsafe_werkzeug=True)
def api_history():
  return jsonify(get_metrics_history())
def bg():
  while True:
    try:
      m = collect_server_metrics()
      socketio.emit("server_update", m)
      socketio.emit("api_update", get_api_stats_summary())
    except:
      pass
    time.sleep(10)
    
if __name__ == "__main__":
  threading.Thread(target=bg, daemon=True).start()
  socketio.run(app, host="0.0.0.0", port=8088, allow_unsafe_werkzeug=True)
