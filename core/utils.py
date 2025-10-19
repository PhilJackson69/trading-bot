import requests
import os

def send_slack_alert(message: str):
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        print("⚠️ SLACK_WEBHOOK_URL not set in environment.")
        return

    payload = {
        "text": f"📣 Trade Alert:\n{message}"
    }

    try:
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
        print("✅ Slack alert sent.")
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send Slack alert: {e}")
