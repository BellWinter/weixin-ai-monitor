  #!/bin/bash

  cd /home/ai-monitor

  echo "启动 AI 监控系统..."

  # 初始化数据库
  python3 database/init_db.py

  # 启动定时任务
  python3 scheduler.py &

  # 启动 Web 服务
  python3 app.py
