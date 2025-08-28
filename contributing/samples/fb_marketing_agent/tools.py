"""
Module này chứa các tool được triển khai cho agent Famarex.
Mỗi hàm tương ứng với một tool được định nghĩa trong system prompt.
"""
import json
from typing import Optional
from datetime import datetime, timedelta
import pandas as pd

# Import các hàm đọc dữ liệu chuyên dụng từ data_reader
from .data_reader import (
    read_business_metric,
    read_page_info,
    read_fb_content_plan,
    read_fb_page_metric_by_date_range,
    read_fb_post_metric_by_postid_date_range
)
# Import các thư viện cần thiết cho tool gen_image
import vertexai
from vertexai.vision_models import ImageGenerationModel
import uuid
import os

# --- CẤU HÌNH CHO CÁC TOOL ---
# Các biến này sẽ được đọc từ file .env của bạn
GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT")
GOOGLE_CLOUD_LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")

# --- TOOLS SÁNG TẠO VÀ QUẢN LÝ NỘI DUNG ---

# def create_content_plan(business_info_json: str, page_info_json: str) -> str:
#     """Create content plan based on user input and provided business/page info."""
#     print("LOG: Tool 'create_content_plan' đang được gọi với dữ liệu kinh doanh và thông tin trang.")
#     # TODO: Đây là nơi bạn sẽ gọi đến một LLM khác với prompt chi tiết
#     # để tạo ra một kế hoạch nội dung thực sự dựa trên dữ liệu đầu vào.
    
#     # Dữ liệu giả lập dựa trên cấu trúc yêu cầu
#     return (
#         "date|channel|channel_id|title|description\n"
#         "2025-09-01|Superb Fanpage|111|Chào tháng 9|Dựa trên business metric, bài viết cần đạt 500 engagement.\n"
#         "2025-09-03|Superb Fanpage|111|Sản phẩm mới|Dựa trên business metric, bài viết cần đạt 10000 impressions."
#     )

def gen_image(prompt: str) -> str:
    """Gen image by prompt"""
    print(f"LOG: Tool 'gen_image' được gọi với prompt: '{prompt}'")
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
        return f"Đã tạo ảnh thành công và lưu tại: {file_path}"
    except Exception as e:
        return f"Rất tiếc, tôi không thể tạo ảnh: {e}"

def insert_content_plan(content_plan_text: str) -> str:
    """Parse data to DB structure and Insert content plan to DB"""
    print("LOG: Tool 'insert_content_plan' được gọi.")
    # TODO: Triển khai logic ghi `content_plan_text` vào Google Sheets/DB.
    return "success"

def publish_post_to_fb(channel_id: str, content: str, media_url: Optional[str] = None) -> str:
    """Call to publish post on FB page"""
    print(f"LOG: Tool 'publish_post_to_fb' đang đăng bài lên kênh {channel_id}.")
    # TODO: Triển khai logic gọi Facebook Graph API.
    return "success"

# --- TOOLS TRUY VẤN DỮ LIỆU ---

def get_business_metric() -> str:
    """Lấy các chỉ số kinh doanh cốt lõi từ Google Sheets."""
    print("LOG: Tool 'get_business_metric' được gọi.")
    business_data = read_business_metric()
    if isinstance(business_data, str):
        return business_data # Trả về lỗi
    return json.dumps(business_data, indent=2, ensure_ascii=False)

def check_page_info() -> str:
    """Call to check page info"""
    print("LOG: Tool 'check_page_info' được gọi.")
    page_data = read_page_info()
    if isinstance(page_data, str):
        return page_data # Trả về lỗi
    return json.dumps(page_data, indent=2, ensure_ascii=False)

def get_tasks_by_date_and_page_id(date: str, channel_id: str) -> str:
    """Call to get tasks information by date and channel_id"""
    print(f"LOG: Tool 'get_tasks_by_date_and_page_id' được gọi cho ngày {date}, kênh {channel_id}.")
    all_tasks = read_fb_content_plan()
    if isinstance(all_tasks, str):
        return all_tasks # Trả về lỗi
    
    # Lọc task theo đúng ngày và kênh
    df = pd.DataFrame(all_tasks)
    df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
    
    # Chuyển channel_id sang chuỗi để so sánh
    df['channel_id'] = df['channel_id'].astype(str)

    matched_tasks = df[(df['date'] == date) & (df['channel_id'] == channel_id)]
    
    if matched_tasks.empty:
        return f"Không có công việc nào cho kênh {channel_id} vào ngày {date}."
        
    return matched_tasks.to_json(orient='records', indent=2)

def get_page_metric_by_date_channel_id_metric(date: str, channel_id: str, metric: str) -> str:
    """Call to get page metric by date, channel_id, metric"""
    print(f"LOG: Tool 'get_page_metric' được gọi cho {date}, {channel_id}, {metric}.")
    all_metrics = read_fb_page_metric_by_date_range()
    if isinstance(all_metrics, str):
        return all_metrics

    df = pd.DataFrame(all_metrics)
    df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
    df['channel_id'] = df['channel_id'].astype(str)

    matched = df[(df['date'] == date) & (df['channel_id'] == channel_id) & (df['metric'].str.lower() == metric.lower())]
    
    if matched.empty:
        return f"Không tìm thấy chỉ số '{metric}' cho kênh {channel_id} vào ngày {date}."
    
    value = matched.iloc[0]['value']
    return f"Chỉ số '{metric}' của kênh {channel_id} vào ngày {date} là: {value}"

# --- (Các tool khác giữ nguyên dạng mock để bạn hoàn thiện sau) ---

def get_post_metric_by_date_post_id_metric(date: str, post_id: str, metric: str) -> str:
    """Call to get post metric by date, post_id, metric"""
    return f"[MOCK] Metric '{metric}' for post {post_id} on {date} is 85."

def update_task_status_by_id(task_id: str, status: str) -> str:
    """Update task information by id"""
    return "success"

def update_task_content_by_id(task_id: str, content: str) -> str:
    """Update task content by id"""
    return "success"

def update_task_media_url_by_id(task_id: str, media_url: str) -> str:
    """Update task media url by id"""
    return "success"

def create_sql_base_on_input(text: str) -> str:
    """Call to create SQL based on input"""
    return f"SELECT * FROM mock_table WHERE text LIKE '%{text}%';"

def query_db_by_sql(sql: str) -> str:
    """Call to query data by SQL"""
    return "[MOCK] Query result: 15000 impressions"