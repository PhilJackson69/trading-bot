import os
import requests
from dotenv import load_dotenv

load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

def send_slack_alert(message):
    if not SLACK_WEBHOOK_URL:
        print("❌ SLACK_WEBHOOK_URL is not set.")
        return

    payload = {
        "text": f"🚨 *Slack Test Alert:* {message}"
    }

    response = requests.post(SLACK_WEBHOOK_URL, json=payload)

    if response.status_code == 200:
        print("✅ Slack alert sent successfully.")
    else:
        print(f"❌ Failed to send Slack alert. Status code: {response.status_code}, Response: {response.text}")

# 🔁 Test the alert
send_slack_alert("This is a test alert from your trading bot.")
