from datetime import datetime
from zoneinfo import ZoneInfo
from pydantic_ai import Agent, ModelSettings
import os

os.environ["PYDANTIC_AI_NO_BANNER"] = "1"

# 1. Define your plain Python function
def get_current_time(timezone: str) -> str:
    print(f"Tool invoked for timezone: {timezone}")
    """Get the current local time for a valid IANA timezone (e.g., 'Europe/London', 'Asia/Tokyo')."""
    return datetime.now(ZoneInfo(timezone)).strftime("%Y-%m-%d %H:%M:%S %Z")

# 2. Configure the Agent with ModelSettings, tools, and system_prompt
agent = Agent(
    "openai:gpt-4o-mini",
    system_prompt="You are a helpful time assistant. Always use the get_current_time tool to answer time questions.",
    tools=[get_current_time],  # Alternative to @agent.tool_plain decorator
    model_settings=ModelSettings(
        temperature=0.2,
        max_tokens=100,
        top_p=1.0,
        seed=42,
        timeout=30.0,
    ),
)

async def call_llm(query: str) -> str:
    # 3. Run synchronously (or `await agent.run(...)` inside async A2A executors)
    result = await agent.run(query)
    return result.output
    #print(result.output)

