import gspread
import os
from typing import Optional
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

# Tải các biến môi trường
load_dotenv()

# --- CẤU HÌNH VÀ HÀM XÁC THỰC ---

SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
SERVICE_ACCOUNT_FILE = os.getenv("SERVICE_ACCOUNT_FILE_PATH")

# BỔ SUNG HÀM CÒN THIẾU Ở ĐÂY
def get_credentials():
    """Tạo và trả về một đối tượng credentials từ file service account."""
    if not SERVICE_ACCOUNT_FILE or not os.path.exists(SERVICE_ACCOUNT_FILE):
        raise FileNotFoundError(
            "Không tìm thấy file service account. "
            "Vui lòng kiểm tra biến môi trường SERVICE_ACCOUNT_FILE_PATH."
        )
    
    scopes = ["https://www.googleapis.com/auth/cloud-platform", "https://www.googleapis.com/auth/spreadsheets"]
    return Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scopes)


# --- HÀM ĐỌC SHEET ĐA NĂNG ---

def read_sheet(worksheet_name: str, range_name: Optional[str] = None) -> list | str:
    """
    Đọc dữ liệu từ một worksheet.
    - Nếu có range_name, đọc theo vùng.
    - Nếu không có range_name, đọc toàn bộ sheet và trả về dưới dạng list of dicts.
    """
    try:
        credentials = get_credentials() # Bây giờ hàm này đã tồn tại
        client = gspread.authorize(credentials)
        sheet = client.open_by_key(SHEET_ID)
        worksheet = sheet.worksheet(worksheet_name)

        if range_name:
            return worksheet.get(range_name)
        else:
            return worksheet.get_all_records()

    except gspread.exceptions.WorksheetNotFound:
        return f"Lỗi: Không tìm thấy worksheet có tên '{worksheet_name}'."
    except Exception as e:
        return f"Đã xảy ra lỗi khi đọc sheet '{worksheet_name}': {e}"


# --- CÁC HÀM ĐỌC CHUYÊN DỤNG ---

def read_business_metric() -> list | str:
    """Đọc toàn bộ dữ liệu từ sheet 'business_metric'."""
    print("LOG: Đang đọc sheet 'business_metric'...")
    return read_sheet(worksheet_name="business_metric")

def read_page_info() -> list | str:
    """Đọc toàn bộ dữ liệu từ sheet 'page_info'."""
    print("LOG: Đang đọc sheet 'page_info'...")
    return read_sheet(worksheet_name="page_info")

def read_fb_content_plan() -> list | str:
    """Đọc toàn bộ dữ liệu từ sheet 'FB_content_plan'."""
    print("LOG: Đang đọc sheet 'FB_content_plan'...")
    return read_sheet(worksheet_name="FB_content_plan")

def read_fb_page_metric_by_date_range() -> list | str:
    """Đọc toàn bộ dữ liệu từ sheet 'FB_page_metric_by_date_range'."""
    print("LOG: Đang đọc sheet 'FB_page_metric_by_date_range'...")
    return read_sheet(worksheet_name="FB_page_metric_by_date_range")

def read_fb_post_metric_by_postid_date_range() -> list | str:
    """Đọc toàn bộ dữ liệu từ sheet 'FB_post_metric_by_postID_date_range'."""
    print("LOG: Đang đọc sheet 'FB_post_metric_by_postID_date_range'...")
    return read_sheet(worksheet_name="FB_post_metric_by_postID_date_range")

def read_draft() -> list | str:
    """Đọc toàn bộ dữ liệu từ sheet 'draft'."""
    print("LOG: Đang đọc sheet 'draft'...")
    return read_sheet(worksheet_name="draft")

def read_pivot_draft() -> list | str:
    """Đọc toàn bộ dữ liệu từ sheet 'pivot draft'."""
    print("LOG: Đang đọc sheet 'pivot draft'...")
    return read_sheet(worksheet_name="pivot draft")