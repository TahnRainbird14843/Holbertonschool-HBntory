import asyncio
import google.genai.types as types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
import re
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "study help"
USER_ID = "user_1"
SESSION_ID = "session_1"


root_agent = LlmAgent(
    model=LiteLlm(model="groq/openai/gpt-oss-120b"),
    name="root_agent",
    instruction=(
        "You will be given a user request, you are to use"
        "the provided tools to get data from a database in order to"
        "answer their request as best as possible"
        "without synthesising any information."
        "If you cannot answer a given request, respond: Your request could not be processed"
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(url="http://127.0.0.1:8000/mcp")
        )
    ],

)

def extract_final_text(event) -> str:
    """This returns only the final answer from the AI.
    The AI's thinking is removed from the text.
    """
    if not event.is_final_response() or not event.content or not event.content.parts:
        return None

    parts_text = []
    for part in event.content.parts:
        if getattr(part, "thought", False):
            continue
        if getattr(part, "text", None):
            parts_text.append(part.text)

    combined = "".join(parts_text).strip()

    return re.sub(r"<think>.*?</think>\s*", "", combined, flags=re.DOTALL).strip()


async def run_local_agent_async(message: str):
    """This sends a message to the AI and returns the answer.
    The AI does not remember any earlier messages.
    """
    session_service = InMemorySessionService()
    # Ensure the session exists
    await session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    try:
        prompt = types.Content(
            role="user",
            parts=[types.Part.from_text(text=message)]
        )
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=prompt,
        ):
            text = extract_final_text(event)
            if text:
                final_answer = text
    finally:
        await runner.close()

    return final_answer


if __name__ == "__main__":
    print(asyncio.run(run_local_agent_async("list all high performance laptops")))