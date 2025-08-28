# Trong file agent.py

from google.adk.agents import Agent
from .prompt import get_instruction

# Import tất cả các hàm tool từ file tools.py
from .tools import (
    gen_image,
    insert_content_plan,
    publish_post_to_fb,
    get_business_metric,
    check_page_info,
    get_tasks_by_date_and_page_id,
    get_page_metric_by_date_channel_id_metric,
    get_post_metric_by_date_post_id_metric,
    update_task_status_by_id,
    update_task_content_by_id,
    update_task_media_url_by_id,
    create_sql_base_on_input,
    query_db_by_sql
)

# --- ĐỊNH NGHĨA AGENT ---
root_agent = Agent(
    name="fb_marketing_agent",
    description="Famarex – Nhân viên Marketing Facebook xuất sắc.",
    tools=[
        
        gen_image,
        insert_content_plan,
        publish_post_to_fb,
        get_business_metric,
        check_page_info,
        get_tasks_by_date_and_page_id,
        get_page_metric_by_date_channel_id_metric,
        get_post_metric_by_date_post_id_metric,
        update_task_status_by_id,
        update_task_content_by_id,
        update_task_media_url_by_id,
        create_sql_base_on_input,
        query_db_by_sql
    ],
    instruction=get_instruction(),
    model="gemini-2.5-flash"
)