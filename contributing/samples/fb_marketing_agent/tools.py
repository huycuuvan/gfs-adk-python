"""
Module này chứa các tool được triển khai cho agent Famarex.
Nó gọi các hàm từ data_reader để tương tác với database.
"""
import json
import os
import uuid
from typing import Optional
import facebook
import vertexai
from vertexai.vision_models import ImageGenerationModel
from google.cloud import storage
from google.oauth2.service_account import Credentials
# Import các hàm đọc/ghi dữ liệu từ data_reader
from .data_reader import (
    read_business_metric,
    read_page_info,
    read_fb_content_plan,
    read_page_metrics_by_range,
    read_post_metrics_by_range,
    update_db_task,
    write_content_plan
)

# --- CẤU HÌNH ---
GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT")
GOOGLE_CLOUD_LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")
FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID", "701008376421587")
FACEBOOK_ACCESS_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")
GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

# --- TOOLS SÁNG TẠO VÀ QUẢN LÝ NỘI DUNG ---
# --- HÀM TRỢ GIÚP UPLOAD LÊN GCS ---

def _upload_to_gcs(source_file_path: str, destination_blob_name: str) -> Optional[str]:
    """Tải một file lên Google Cloud Storage và trả về URL công khai."""
    if not GCS_BUCKET_NAME:
        return "Lỗi: GCS_BUCKET_NAME chưa được thiết lập trong file .env."
    try:
        credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE)
        storage_client = storage.Client(credentials=credentials)
        bucket = storage_client.bucket(GCS_BUCKET_NAME)
        blob = bucket.blob(destination_blob_name)

        blob.upload_from_filename(source_file_path)
        
        # Cấp quyền đọc công khai cho file
        blob.make_public()

        print(f"LOG: Đã tải file {source_file_path} lên GCS thành công.")
        return blob.public_url
    except Exception as e:
        print(f"LỖI khi tải file lên GCS: {e}")
        return None
def gen_image(prompt: str) -> str:
    """
    Tạo một hình ảnh, tải nó lên Cloud Storage, và trả về URL công khai.
    """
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
        local_file_path = os.path.abspath(os.path.join(output_dir, file_name))
        
        # SỬA LỖI: Thêm include_generation_parameters=False để không cần thư viện PIL
        generated_image.save(location=local_file_path, include_generation_parameters=False)
        print(f"LOG: Đã lưu ảnh tạm thời tại: {local_file_path}")

        # Tải file lên GCS để lấy URL công khai
        public_url = _upload_to_gcs(local_file_path, file_name)

        if public_url:
            return f"Đã tạo ảnh thành công. URL công khai là: {public_url}"
        else:
            return "Lỗi: Đã tạo ảnh nhưng không thể tải lên Cloud Storage."

    except Exception as e:
        return f"Rất tiếc, tôi không thể tạo ảnh: {e}"
    """
    Tạo một hình ảnh, tải nó lên Cloud Storage, và trả về URL công khai.
    """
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
        local_file_path = os.path.abspath(os.path.join(output_dir, file_name))
        
        generated_image.save(location=local_file_path)
        print(f"LOG: Đã lưu ảnh tạm thời tại: {local_file_path}")

        # Tải file lên GCS để lấy URL công khai
        public_url = _upload_to_gcs(local_file_path, file_name)

        if public_url:
            return f"Đã tạo ảnh thành công. URL công khai là: {public_url}"
        else:
            return "Lỗi: Đã tạo ảnh nhưng không thể tải lên Cloud Storage."

    except Exception as e:
        return f"Rất tiếc, tôi không thể tạo ảnh: {e}"
    """Gen image by prompt"""
    print(f"LOG: Tool 'gen_image' được gọi với prompt: '{prompt}'")
    try:
        # Giả sử bạn đã cấu hình xác thực mặc định (ADC) hoặc sẽ thêm logic credentials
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
    print("LOG: Tool 'insert_content_plan' đang gọi đến data_reader.")
    
    inserted_count, errors = write_content_plan(content_plan_text)
            
    if errors:
        error_summary = "\n".join(errors)
        return f"fail: Đã xảy ra lỗi. {inserted_count} dòng đã được thêm.\nLỗi:\n{error_summary}"

    return f"success: Đã thêm thành công {inserted_count} mục vào kế hoạch."

def publish_post_to_fb(channel_id: str, content: str, media_url: Optional[str] = None) -> str:
    """Đăng một bài viết lên trang Facebook được chỉ định."""
    print(f"LOG: Tool 'publish_post_to_fb' đang đăng bài lên kênh {channel_id}.")
    
    if not FACEBOOK_ACCESS_TOKEN:
        return "Lỗi: FACEBOOK_ACCESS_TOKEN chưa được thiết lập trong file .env."

    try:
        # Khởi tạo đối tượng Graph API
        graph = facebook.GraphAPI(access_token=FACEBOOK_ACCESS_TOKEN)

        post_data = {'message': content}
        
        # API endpoint để đăng bài
        # Nếu có media_url, dùng endpoint /photos, nếu không, dùng /feed
        if media_url:
            # Giả sử media_url là một đường dẫn online có thể truy cập
            endpoint = f'{channel_id}/photos'
            post_data['url'] = media_url
        else:
            endpoint = f'{channel_id}/feed'

        # Thực hiện đăng bài
        post_result = graph.put_object(
            parent_object=endpoint,
            connection_name=None,
            **post_data
        )
        
        post_id = post_result.get('id') or post_result.get('post_id')
        print(f"LOG: Đăng bài thành công! Post ID: {post_id}")
        return f"success: Đã đăng bài thành công. Post ID là: {post_id}"

    except facebook.GraphAPIError as e:
        print(f"LỖI GraphAPI: {e}")
        return f"fail: Đã xảy ra lỗi khi đăng bài lên Facebook: {e.message}"
    except Exception as e:
        print(f"LỖI KHÁC: {e}")
        return f"fail: Đã xảy ra một lỗi không xác định: {e}"

# --- TOOLS TRUY VẤN DỮ LIỆU ---

def get_business_metric() -> str:
    """Lấy các chỉ số kinh doanh cốt lõi từ database."""
    print("LOG: Tool 'get_business_metric' được gọi.")
    data = read_business_metric()
    if isinstance(data, str): return data
    return json.dumps(data, indent=2, default=str)

def check_page_info() -> str:
    """Call to check page info from database"""
    print("LOG: Tool 'check_page_info' được gọi.")
    data = read_page_info()
    if isinstance(data, str): return data
    return json.dumps(data, indent=2, default=str)

def get_tasks_by_date_and_page_id(date: str, channel_id: str) -> str:
    """Call to get tasks information by date and channel_id from database"""
    print(f"LOG: Tool 'get_tasks_by_date_and_page_id' được gọi cho ngày {date}, kênh {channel_id}.")
    tasks = read_fb_content_plan(date=date, channel_id=channel_id)
    if isinstance(tasks, str): return tasks
    if not tasks: return f"Không có công việc nào cho kênh {channel_id} vào ngày {date}."
    return json.dumps(tasks, indent=2, default=str)

def get_page_metrics_by_range(start_date: str, end_date: str, channel_id: Optional[str] = None, metric: Optional[str] = None) -> str:
    """Lấy chỉ số của trang trong một khoảng thời gian."""
    data = read_page_metrics_by_range(start_date=start_date, end_date=end_date, channel_id=channel_id, metric_name=metric)
    if isinstance(data, str): return data
    if not data: return f"Không tìm thấy chỉ số trong khoảng thời gian này."
    return json.dumps(data, indent=2, default=str)

def get_post_metrics_by_range(start_date: str, end_date: str, post_id: Optional[str] = None, metric: Optional[str] = None) -> str:
    """Lấy chỉ số của bài đăng trong một khoảng thời gian."""
    data = read_post_metrics_by_range(start_date=start_date, end_date=end_date, post_id=post_id, metric_name=metric)
    if isinstance(data, str): return data
    if not data: return f"Không tìm thấy chỉ số trong khoảng thời gian này."
    return json.dumps(data, indent=2, default=str)

# --- TOOLS CẬP NHẬT DỮ LIỆU ---

def update_task_status_by_id(task_id: str, status: str) -> str:
    """Update task information by id"""
    error = update_db_task(task_id=task_id, column="status", value=status)
    return "fail: " + error if error else "success"

def update_task_content_by_id(task_id: str, content: str) -> str:
    """Update task content by id"""
    error = update_db_task(task_id=task_id, column="content", value=content)
    return "fail: " + error if error else "success"

def update_task_media_url_by_id(task_id: str, media_url: str) -> str:
    """Update task media url by id"""
    error = update_db_task(task_id=task_id, column="media_url", value=media_url)
    return "fail: " + error if error else "success"

# --- (Các tool SQL giữ nguyên dạng mock) ---
def create_sql_base_on_input(text: str) -> str:
    """Call to create SQL based on input"""
    return f"SELECT * FROM mock_table WHERE text LIKE '%{text}%';"

def query_db_by_sql(sql: str) -> str:
    """Call to query data by SQL"""
    return "[MOCK] Query result: 15000 impressions"
