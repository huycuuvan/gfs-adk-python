# --- IMPORTS (Đã được dọn dẹp) ---
import os
import uuid
from datetime import datetime
from typing import Optional, List

import gspread
import pandas as pd
import vertexai
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.oauth2.service_account import Credentials
from vertexai.vision_models import ImageGenerationModel

# --- Import instruction từ file prompt.py ---
# Điều này sẽ hoạt động sau khi bạn thêm file __init__.py
from .prompt import get_instruction

# --- CẤU HÌNH ---
load_dotenv()

SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
SERVICE_ACCOUNT_FILE = os.getenv("SERVICE_ACCOUNT_FILE_PATH")
GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT")
GOOGLE_CLOUD_LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")

# --- HÀM KẾT NỐI GOOGLE SHEETS ---

def get_gsheet_client():
    """Tạo client để kết nối với Google Sheets."""
    creds = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    return gspread.authorize(creds)

def read_sheet(worksheet_name: str, range_name: str) -> list | str:
    """Đọc dữ liệu từ một worksheet và vùng cụ thể trong Google Sheet."""
    if not SERVICE_ACCOUNT_FILE or not os.path.exists(SERVICE_ACCOUNT_FILE):
        return "Lỗi: Không tìm thấy tệp service account."
    if not SHEET_ID:
        return "Lỗi: Biến môi trường GOOGLE_SHEET_ID chưa được thiết lập."
    try:
        client = get_gsheet_client()
        sheet = client.open_by_key(SHEET_ID)
        worksheet = sheet.worksheet(worksheet_name)
        return worksheet.get(range_name)
    except gspread.exceptions.SpreadsheetNotFound:
        return f"Lỗi: Không tìm thấy worksheet có tên '{worksheet_name}'."
    except Exception as e:
        return f"Đã xảy ra lỗi khi truy cập Google Sheets: {e}"

# --- ĐỊNH NGHĨA CÁC TOOLS ---

def create_content_plan(text: str) -> str:
    """Tạo kế hoạch nội dung dựa trên yêu cầu đầu vào của người dùng."""
    print(f"LOG: Đang tạo kế hoạch nội dung cho: '{text}'")
    return f"[MOCK] Kế hoạch nội dung cho '{text}': 1. Bài đăng giới thiệu sản phẩm. 2. Video unboxing. 3. Livestream Q&A."

def gen_image(prompt: str) -> str:
    """Tạo một hình ảnh từ prompt bằng cách sử dụng Vertex AI Imagen."""
    print(f"LOG: Nhận yêu cầu tạo ảnh với prompt: '{prompt}'")
    try:
        vertexai.init(project=GOOGLE_CLOUD_PROJECT, location=GOOGLE_CLOUD_LOCATION)
        model = ImageGenerationModel.from_pretrained("imagegeneration@006")
        response = model.generate_images(prompt=prompt, number_of_images=1)
        generated_image = response.images[0]
        output_dir = "generated_images"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        file_name = f"{uuid.uuid4()}.png"
        file_path = os.path.join(output_dir, file_name)
        generated_image.save(location=file_path, include_generation_parameters=False)
        print(f"LOG: Đã lưu ảnh thành công tại: {file_path}")
        return f"Đã tạo ảnh thành công và lưu tại: {file_path}"
    except Exception as e:
        print(f"ERROR: Lỗi khi tạo ảnh: {e}")
        return f"Rất tiếc, đã xảy ra lỗi khi tạo ảnh: {e}"

# --- (Các tool mock khác giữ nguyên) ---

def gen_short_video(prompt: str) -> str:
    """Tạo một video ngắn từ một đoạn mô tả (prompt)."""
    print(f"LOG: Đang tạo video ngắn với prompt: '{prompt}'")
    safe_prompt = prompt.replace(" ", "_")
    return f"https://mock-video-service.com/{safe_prompt}.mp4"

def insert_content_plan(content_plan_text: str) -> str:
    """Phân tích và chèn kế hoạch nội dung vào cơ sở dữ liệu hoặc Google Sheets."""
    print(f"LOG: Đang chèn kế hoạch nội dung vào DB...")
    return "success"

def check_page_info() -> str:
    """Gọi để kiểm tra và lấy danh sách thông tin các trang (page) đang quản lý."""
    print("LOG: Đang kiểm tra thông tin các trang...")
    return "[MOCK] Danh sách trang: Page A (ID: 111), Page B (ID: 222)."

def get_tasks_by_date_and_page_id(date: str, channel_id: str) -> str:
    """Lấy thông tin các công việc (task) theo ngày (YYYY-MM-DD) và ID của kênh/trang."""
    print(f"LOG: Lấy công việc ngày {date} cho kênh {channel_id}...")
    return f"[MOCK] Công việc cho kênh {channel_id} ngày {date}: 1. Đăng bài lúc 9h sáng."

def get_page_metric_by_date_channel_id_metric(date: str, channel_id: str, metric: str) -> str:
    """Lấy chỉ số (metric) của trang theo ngày (YYYY-MM-DD), ID kênh và tên chỉ số."""
    print(f"LOG: Lấy chỉ số '{metric}' ngày {date} cho kênh {channel_id}...")
    return f"[MOCK] Chỉ số '{metric}' của kênh {channel_id} ngày {date} là 1500."

# --- (Các tool mock khác bạn có thể thêm vào nếu cần) ---

def analyze_metrics_from_sheet(
    worksheet_name: str, start_date: str, end_date: str,
    channel_id: Optional[str] = None, metrics: Optional[List[str]] = None
) -> str:
    """Phân tích và tổng hợp các chỉ số marketing từ một worksheet cụ thể trong Google Sheets."""
    data = read_sheet(worksheet_name, 'A2:E')
    if isinstance(data, str):
        return data
    if not data:
        return f"Không có dữ liệu trong worksheet '{worksheet_name}'."
    df = pd.DataFrame(data, columns=['date', 'channel_id', 'metric', 'value', 'last_update_date'])
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['value'] = pd.to_numeric(df['value'], errors='coerce')
    df.dropna(subset=['date', 'value'], inplace=True)
    try:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
    except ValueError:
        return "Lỗi: Định dạng ngày không hợp lệ. Vui lòng dùng 'YYYY-MM-DD'."
    filtered_df = df[(df['date'] >= start_dt) & (df['date'] <= end_dt)]
    if channel_id:
        filtered_df = filtered_df[filtered_df['channel_id'] == channel_id]
    if metrics:
        filtered_df = filtered_df[filtered_df['metric'].isin(metrics)]
    if filtered_df.empty:
        return f"Không tìm thấy dữ liệu phù hợp."
    summary = filtered_df.pivot_table(index='metric', values='value', aggfunc='sum')
    title_channel = f"cho kênh {channel_id}" if channel_id else "cho tất cả các kênh"
    result = f"Kết quả phân tích từ {start_date} đến {end_date} {title_channel}:\n"
    for metric, row in summary.iterrows():
        result += f"- Tổng {metric}: {int(row['value'])}\n"
    return result.strip()

# --- ĐỊNH NGHĨA AGENT ---
root_agent = Agent(
    name="fb_marketing_agent",
    description="Agent hỗ trợ các tác vụ marketing trên Facebook.",
    tools=[
        analyze_metrics_from_sheet,
        create_content_plan,
        gen_image,
        gen_short_video,
        insert_content_plan,
        check_page_info,
        get_tasks_by_date_and_page_id,
        get_page_metric_by_date_channel_id_metric,
        # Thêm các tool khác vào đây nếu bạn đã định nghĩa chúng
    ],
    instruction=get_instruction(),
    model="gemini-2.5-flash" # Sửa lại tên model cho chính xác
)