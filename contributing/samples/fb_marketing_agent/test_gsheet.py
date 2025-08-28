import gspread
from google.oauth2.service_account import Credentials

SHEET_ID = "1NJFQ5E1eEpaTc5jfQysNXOVVXHQWBfe5f2RgoqmL3f0"
SERVICE_ACCOUNT_FILE = "D:/adk-python/contributing/samples/fb_marketing_agent/service (1).json"
def get_gsheet_client():
    creds = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    return gspread.authorize(creds)

def read_sheet(range_name):
    client = get_gsheet_client()
    sheet = client.open_by_key(SHEET_ID)
    worksheet = sheet.sheet1
    return worksheet.get(range_name)

if __name__ == "__main__":
    data = read_sheet("A1:C5")
    print("Kết quả đọc sheet:", data)