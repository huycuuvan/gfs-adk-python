# weather_agent_demo.py

# Import các thư viện cần thiết
import asyncio
# Nếu dùng ADK:
from google.adk import Agent, Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
# ... các import khác ...
from google.genai.types import Content, Part
# Đây là một hằng số giả định cho tên model, bạn cần thay thế
# bằng tên model thực tế nếu dùng thư viện google.genai
MODEL_GEMINI_2_0_FLASH = "gemini-2.5-flash" 
from dotenv import load_dotenv
load_dotenv()
# --- Bước 1: Định nghĩa Tool (get_weather) ---
def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city (e.g., "New York", "London", "Tokyo").

    Returns:
        dict: A dictionary containing the weather information.
              Includes a 'status' key ('success' or 'error').
              If 'success', includes a 'report' key with weather details.
              If 'error', includes an 'error_message' key.
    """
    print(f"--- Tool: get_weather called for city: {city} ---")
    city_normalized = city.lower().replace(" ", "")

    mock_weather_db = {
        "newyork": {"status": "success", "report": "The weather in New York is sunny with a temperature of 25°C."},
        "london": {"status": "success", "report": "It's cloudy in London with a temperature of 15°C."},
        "tokyo": {"status": "success", "report": "Tokyo is experiencing light rain and a temperature of 18°C."},
    }

    if city_normalized in mock_weather_db:
        return mock_weather_db[city_normalized]
    else:
        return {"status": "error", "error_message": f"Sorry, I don't have weather information for '{city}'."}

# --- Bước 2: Định nghĩa Agent (weather_agent) ---
AGENT_MODEL = MODEL_GEMINI_2_0_FLASH

weather_agent = Agent(
    name="weather_agent_v1",
    model=AGENT_MODEL,
    description="Provides weather information for specific cities.",
    instruction="You are a helpful weather assistant. "
                "When the user asks for the weather in a specific city, "
                "use the 'get_weather' tool to find the information. "
                "If the tool returns an error, inform the user politely. "
                "If the tool is successful, present the weather report clearly.",
    tools=[get_weather],
)

print(f"Agent '{weather_agent.name}' created using model '{AGENT_MODEL}'.")

# --- Bước 3: Setup Runner và Session Service ---
session_service = InMemorySessionService()

# Định danh cho phiên làm việc
APP_NAME = "weather_tutorial_app"
USER_ID = "user_1"
SESSION_ID = "session_001"

# Tạo phiên làm việc (session)
async def create_session_and_runner():
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID
    )
    print(f"Session created: App='{APP_NAME}', User='{USER_ID}', Session='{SESSION_ID}'")
    
    # Khởi tạo Runner
    runner = Runner(
        agent=weather_agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    print(f"Runner created for agent '{runner.agent.name}'.")
    return runner

# --- Bước 4: Định nghĩa hàm tương tác với Agent ---
async def call_agent_async(query: str, runner, user_id, session_id):
    """Sends a query to the agent and prints the final response."""
    print(f"\n>>> User Query: {query}")

    content = Content(role='user', parts=[Part(text=query)])
    final_response_text = "Agent did not produce a final response."

    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=content):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response_text = event.content.parts[0].text
            elif event.actions and event.actions.escalate:
                final_response_text = f"Agent escalated: {event.error_message or 'No specific message.'}"
            break
            
    print(f"<<< Agent Response: {final_response_text}")

# --- Bước 5: Chạy toàn bộ cuộc trò chuyện ---
async def run_conversation():
    # Tạo runner trước khi chạy các cuộc hội thoại
    runner = await create_session_and_runner()

    await call_agent_async("What is the weather like in London?",
                           runner=runner,
                           user_id=USER_ID,
                           session_id=SESSION_ID)

    await call_agent_async("How about Paris?",
                           runner=runner,
                           user_id=USER_ID,
                           session_id=SESSION_ID)

    await call_agent_async("Tell me the weather in New York",
                           runner=runner,
                           user_id=USER_ID,
                           session_id=SESSION_ID)

# Điểm khởi đầu của chương trình
if __name__ == "__main__":
    try:
        asyncio.run(run_conversation())
    except Exception as e:
        print(f"An error occurred: {e}")