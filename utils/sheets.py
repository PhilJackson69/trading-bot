import os
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_SHEETS_CREDENTIALS_PATH")
SPREADSHEET_NAME = os.getenv("GOOGLE_SHEETS_SPREADSHEET_NAME")

creds = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES
)

service = build("sheets", "v4", credentials=creds)
sheet_metadata = service.spreadsheets().get(spreadsheetId=SPREADSHEET_NAME).execute()
sheet_id = sheet_metadata["sheets"][0]["properties"]["sheetId"]

sheet = service.spreadsheets()

def log_trade_to_google_sheets(ticker, action, entry_price, sl_atr, tp_pct, size):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    values = [[now, ticker, action, f"{entry_price:.2f}", f"{sl_atr:.2f}", f"{tp_pct:.2%}", size]]
    body = {"values": values}

    sheet.values().append(
        spreadsheetId=SPREADSHEET_NAME,
        range="Sheet1!A1",
        valueInputOption="USER_ENTERED",
        insertDataOption="INSERT_ROWS",
        body=body
    ).execute()
