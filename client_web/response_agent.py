import asyncio
import sys
import google.genai.types as types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm


APP_NAME = "study help"
USER_ID = "user_1"
SESSION_ID = "session_1"


root_agent = LlmAgent(
    model=LiteLlm(model="ollama_chat/mimo-v2.6"),
    name="explainer_agent",
    instruction="You will be given a task or question regarding" \
    "inventory stock which is being managed across several branches." \
    "You will be given tools to query several databases in order to construct" \
    "a concise and relevant answer. If a valid answer does not exist" \
    "you are to response to the user that you are not able to complete" \
    "the task, you must not fabricate data."
)

async def run_local_agent_async(message: str):
    session_service = InMemorySessionService()
    # Ensure the session exists
    await session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    # User message as ADK Content
    content = types.Content(role="user", parts=[types.Part(text=message)])

    got_final = False
    async for event in runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content):
        if hasattr(event, "is_final_response") and event.is_final_response():
            got_final = True
            print("\n=== FINAL ANSWER ===")
            try:
                response = event.content.parts[1].text

            except Exception:
                return event
            
            return response

    if not got_final:
        return "\n(No final response event received.)"

    return None

if __name__ == "__main__":
    asyncio.run(run_local_agent_async(sys.argv[1]))
