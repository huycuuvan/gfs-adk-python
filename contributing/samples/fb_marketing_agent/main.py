
import asyncio
from agent import root_agent
from google.adk.runners import InMemoryRunner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai.types import Content, Part
from dotenv import load_dotenv
load_dotenv()
APP_NAME = "fb_marketing_app"
USER_ID = "user_1"

async def main():
	print("FB Marketing Agent Chat Demo. Gõ 'exit' để thoát.")
	runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
	session = await runner.session_service.create_session(app_name=APP_NAME, user_id=USER_ID)

	while True:
		user_input = input("Bạn: ")
		if user_input.strip().lower() == 'exit':
			break
		try:
			content = Content(role='user', parts=[Part.from_text(text=user_input)])
			final_response = None
			async for event in runner.run_async(user_id=USER_ID, session_id=session.id, new_message=content):
				if event.content and event.content.parts and event.content.parts[0].text:
					final_response = event.content.parts[0].text
			if final_response:
				print("Agent:", final_response)
			else:
				print("Agent: [Không có phản hồi]")
		except Exception as e:
			print(f"[Lỗi]: {e}")

if __name__ == "__main__":
	asyncio.run(main())
