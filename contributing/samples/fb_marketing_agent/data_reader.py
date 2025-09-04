"""
Module này chứa các hàm để đọc và ghi dữ liệu từ database PostgreSQL.
Đây là lớp truy cập dữ liệu (Data Access Layer) duy nhất của ứng dụng.
"""
import os
import uuid
from typing import List, Dict, Any, Union, Optional, Tuple
from datetime import datetime
# Import hàm kết nối DB từ file db_connector.py
from .db_connector import get_db_connection
import google.generativeai as genai
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
# --- HÀM TRỢ GIÚP ĐA NĂNG ---

def _execute_query(query: str, params: tuple = None) -> Union[List[Dict[str, Any]], str]:
    """Thực thi một câu lệnh SELECT và trả về kết quả dưới dạng list of dicts."""
    conn = get_db_connection()
    if not conn:
        return "Lỗi: Không thể kết nối đến database."
    try:
        with conn.cursor() as cur:
            cur.execute(query, params or ())
            if cur.description is None:
                return []
            colnames = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            return [dict(zip(colnames, row)) for row in rows]
    except Exception as e:
        return f"Lỗi khi thực thi truy vấn: {e}"
    finally:
        if conn:
            conn.close()

def _execute_commit(query: str, params: tuple) -> Optional[str]:
    """Thực thi một câu lệnh INSERT, UPDATE, DELETE và commit thay đổi."""
    conn = get_db_connection()
    if not conn:
        return "Lỗi: Không thể kết nối đến database."
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            conn.commit()
        return None # Thành công
    except Exception as e:
        conn.rollback()
        return f"Lỗi khi thực thi lệnh ghi: {e}"
    finally:
        if conn:
            conn.close()
def _generate_metadata_tags(title: str, description: str) -> str:
    """Sử dụng Gemini để tạo metadata (tags) từ title và description."""
    if not GOOGLE_API_KEY:
        return "no_api_key"
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = (
            f"Based on the following title and description for a Facebook post, "
            f"generate 3 to 5 relevant label as a comma-separated list.\n\n"
            f"Title: {title}\n"
            f"Description: {description}\n\n"
            f"Tags:"
        )
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Lỗi khi sinh metadata: {e}")
        return f"metadata_generation_error: {e}"

# --- CÁC HÀM ĐỌC/GHI CHUYÊN DỤNG ---

def read_business_metric() -> Union[List[Dict[str, Any]], str]:
    """Đọc toàn bộ dữ liệu từ bảng 'business_metrics'."""
    print("LOG: Đang đọc bảng 'business_metrics'...")
    return _execute_query("SELECT * FROM business_metric;")

def read_page_info() -> Union[List[Dict[str, Any]], str]:
    """Đọc toàn bộ dữ liệu từ bảng 'page_info'."""
    print("LOG: Đang đọc bảng 'page_info'...")
    return _execute_query("SELECT * FROM page_info;")

def read_fb_content_plan(date: Optional[str] = None, channel_id: Optional[str] = None) -> Union[List[Dict[str, Any]], str]:
    """Đọc dữ liệu từ bảng 'content_plan', có thể lọc theo ngày và channel_id."""
    print("LOG: Đang đọc bảng 'content_plan'...")
    base_query = "SELECT * FROM content_plan"
    filters, params = [], []
    if date:
        filters.append("task_date = %s")
        params.append(date)
    if channel_id:
        filters.append("channel_id = %s")
        params.append(channel_id)
    if filters:
        base_query += " WHERE " + " AND ".join(filters)
    return _execute_query(base_query, tuple(params))



def read_page_metrics_by_range(start_date: str, end_date: str, channel_id: Optional[str] = None, metric_name: Optional[str] = None) -> Union[List[Dict[str, Any]], str]:
    """
    Đọc các chỉ số của trang từ bảng 'page_metrics' trong một khoảng thời gian.
    """
    print(f"LOG: Đọc page_metrics từ {start_date} đến {end_date}...")
    # SỬA LỖI: Thêm ::date để ép kiểu
    base_query = "SELECT * FROM page_metrics WHERE metric_date BETWEEN %s::date AND %s::date"
    params = [start_date, end_date]
    if channel_id:
        base_query += " AND channel_id = %s"
        params.append(channel_id)
    if metric_name:
        base_query += " AND metric_name = %s"
        params.append(metric_name)
    return _execute_query(base_query, tuple(params))

def read_post_metrics_by_range(start_date: str, end_date: str, post_id: Optional[str] = None, metric_name: Optional[str] = None) -> Union[List[Dict[str, Any]], str]:
    """
    Đọc các chỉ số của bài đăng từ bảng 'post_metrics' trong một khoảng thời gian.
    """
    print(f"LOG: Đọc post_metrics từ {start_date} đến {end_date}...")
    # SỬA LỖI: Thêm ::date để ép kiểu
    base_query = "SELECT * FROM post_metrics WHERE metric_date BETWEEN %s::date AND %s::date"
    params = [start_date, end_date]
    if post_id:
        base_query += " AND post_id = %s"
        params.append(post_id)
    if metric_name:
        base_query += " AND metric_name = %s"
        params.append(metric_name)
    return _execute_query(base_query, tuple(params))

def update_db_task(task_id: str, column: str, value: Any) -> Optional[str]:
    """
    Cập nhật một cột cụ thể cho một task và tự động cập nhật last_updated_date.
    """
    print(f"LOG: Cập nhật task {task_id}, cột {column}...")
    
    # Danh sách các cột được phép cập nhật thủ công
    allowed_columns = ["status", "content", "media_url", "publish_time", "post_id"]
    if column not in allowed_columns:
        return f"Lỗi: Cột '{column}' không được phép cập nhật."
        
    # Tự động cập nhật cả cột được yêu cầu và last_updated_date
    query = f"UPDATE content_plan SET {column} = %s, last_updated_date = %s WHERE id = %s;"
    
    # Lấy ngày hiện tại
    current_date = datetime.now().date()
    
    return _execute_commit(query, (value, current_date, task_id))

def write_content_plan(content_plan_text: str) -> Tuple[int, List[str]]:
    """
    Phân tích một chuỗi kế hoạch nội dung, sinh metadata, và chèn vào 'content_plan'.
    """
    lines = content_plan_text.strip().split('\n')
    
    if 'date|channel|channel_id|title|description' in lines[0]:
        lines = lines[1:]

    if not lines:
        return 0, ["Dữ liệu đầu vào rỗng."]

    inserted_count = 0
    errors = []

    sql = """
        INSERT INTO content_plan (id, task_date, last_updated_date, channel, channel_id, title, description, status, meta_data)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);
    """

    for line in lines:
        parts = [p.strip() for p in line.split('|')]
        if len(parts) != 5:
            errors.append(f"Dòng không hợp lệ: '{line}'")
            continue

        task_date, channel, channel_id, title, description = parts
        
        # Sinh metadata
        print(f"LOG: Đang sinh metadata cho title: '{title}'")
        meta_data = _generate_metadata_tags(title, description)
        
        task_id = uuid.uuid4().hex[:6].upper()
        current_date = datetime.now().date()
        
        params = (task_id, task_date, current_date, channel, channel_id, title, description, 'todo', meta_data)
        
        error = _execute_commit(sql, params)
        if error:
            errors.append(error)
        else:
            inserted_count += 1
            
    return inserted_count, errors

    """
    Phân tích một chuỗi kế hoạch nội dung và chèn dữ liệu vào bảng 'content_plan'.
    Trả về một tuple chứa (số dòng đã thêm, danh sách lỗi).
    """
    lines = content_plan_text.strip().split('\n')
    
    if 'date|channel|channel_id|title|description' in lines[0]:
        lines = lines[1:]

    if not lines:
        return 0, ["Dữ liệu đầu vào rỗng."]

    inserted_count = 0
    errors = []

    sql = """
        INSERT INTO content_plan (id, task_date, channel, channel_id, title, description, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s);
    """

    for line in lines:
        parts = [p.strip() for p in line.split('|')]
        if len(parts) != 5:
            errors.append(f"Dòng không hợp lệ: '{line}'")
            continue

        task_date, channel, channel_id, title, description = parts
        task_id = uuid.uuid4().hex[:6].upper()
        params = (task_id, task_date, channel, channel_id, title, description, 'todo')
        
        error = _execute_commit(sql, params)
        if error:
            errors.append(error)
        else:
            inserted_count += 1
            
    return inserted_count, errors
