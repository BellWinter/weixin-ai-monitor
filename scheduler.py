import time
import threading
from collectors.server_collector import collect_server_metrics
from wechat.alert_sender import check_alerts, save_alert

def run_collector():
    while True:
        try:
            metrics = collect_server_metrics()
            print(f"[{time.strftime('%H:%M:%S')}] 采集完成: CPU={metrics['cpu_percent']}%
内存={metrics['memory_percent']}%")
        except Exception as e:
            print(f"采集错误: {e}")
        time.sleep(60)

def run_alert_checker():
    while True:
        try:
            alerts = check_alerts()
            for alert in alerts:
                save_alert(alert)
                print(f"[告警] {alert['type']}: {alert['message']}")
        except Exception as e:
            print(f"告警检查错误: {e}")
        time.sleep(60)

def start_scheduler():
    collector_thread = threading.Thread(target=run_collector, daemon=True)
    alert_thread = threading.Thread(target=run_alert_checker, daemon=True)

    collector_thread.start()
    alert_thread.start()

    print("定时任务已启动")

if __name__ == '__main__':
    start_scheduler()
    while True:
        time.sleep(1)
