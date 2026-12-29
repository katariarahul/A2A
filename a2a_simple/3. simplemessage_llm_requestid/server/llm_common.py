from datetime import datetime
from zoneinfo import ZoneInfo
from pydantic_ai import Agent, ModelSettings
import os

os.environ["PYDANTIC_AI_NO_BANNER"] = "1"

# 1. Define your plain Python function
def get_current_time(timezone: str) -> str:
    """Get the current local time for a valid IANA timezone (e.g., 'Europe/London', 'Asia/Tokyo')."""
    print(f"Tool invoked for timezone: {timezone}")
    """Get the current local time for a valid IANA timezone (e.g., 'Europe/London', 'Asia/Tokyo')."""
    return datetime.now(ZoneInfo(timezone)).strftime("%Y-%m-%d %H:%M:%S %Z")

# 2. Configure the Agent with ModelSettings, tools, and system_prompt
SETTINGS = ModelSettings(temperature=0.2, max_tokens=100, top_p=1.0, seed=42, timeout=30.0)

time_llm = Agent("openai:gpt-4o-mini", tools=[get_current_time], model_settings=SETTINGS,
    system_prompt="You are a time assistant. Always use the get_current_time tool.")
capital_llm = Agent("openai:gpt-4o-mini", model_settings=SETTINGS,
    system_prompt="Answer with the capital city of the country asked about. If unsure, say so.")


async def call_llm(agent: Agent, query: str, request_id: str | None = None) -> str:
    extra = ModelSettings(extra_headers={"X-Request-ID": request_id}) if request_id else None
    return (await agent.run(query, model_settings=extra)).output

