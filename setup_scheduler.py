import os
import subprocess

SERVICE_CONTENT = """[Unit]
Description=Daily Trading Bot
After=network.target

[Service]
Type=oneshot
WorkingDirectory=/home/isaac_bluestein1890/trading-bot
ExecStart=/usr/bin/python3 /home/isaac_bluestein1890/trading-bot/main.py
StandardOutput=append:/home/isaac_bluestein1890/trading-bot/logs/bot.log
StandardError=append:/home/isaac_bluestein1890/trading-bot/logs/bot_errors.log
"""

TIMER_CONTENT = """[Unit]
Description=Runs trading bot every weekday morning at 6:30 AM PST

[Timer]
OnCalendar=Mon..Fri 13:30
Persistent=true

[Install]
WantedBy=timers.target
"""

with open("trading-bot.service", "w") as f:
    f.write(SERVICE_CONTENT)

with open("trading-bot.timer", "w") as f:
    f.write(TIMER_CONTENT)

commands = [
    "sudo mv trading-bot.service /etc/systemd/system/",
    "sudo mv trading-bot.timer /etc/systemd/system/",
    "sudo systemctl daemon-reexec",
    "sudo systemctl daemon-reload",
    "sudo systemctl enable trading-bot.timer",
    "sudo systemctl start trading-bot.timer",
]

for cmd in commands:
    print(f"Running: {cmd}")
    subprocess.run(cmd, shell=True)
