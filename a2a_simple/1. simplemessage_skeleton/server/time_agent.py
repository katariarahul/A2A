"""Time agent: answers 'what time is it ...' on port 9001."""
from datetime import datetime
from zoneinfo import ZoneInfo

import uvicorn

from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import AgentSkill

from a2a_common import build_app, make_card

PORT = 9001

# Keyword -> IANA time zone. Deliberately tiny; extend as you like.
ZONES = {
    "india": "Asia/Kolkata", "delhi": "Asia/Kolkata", "mumbai": "Asia/Kolkata",
    "london": "Europe/London", "uk": "Europe/London",
    "paris": "Europe/Paris", "berlin": "Europe/Berlin",
    "new york": "America/New_York", "nyc": "America/New_York",
    "los angeles": "America/Los_Angeles", "san francisco": "America/Los_Angeles",
    "tokyo": "Asia/Tokyo", "japan": "Asia/Tokyo",
    "singapore": "Asia/Singapore", "dubai": "Asia/Dubai",
    "sydney": "Australia/Sydney",
}


class TimeAgentExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        query = context.get_user_input().lower()
        place, zone = next(
            ((k, v) for k, v in ZONES.items() if k in query), ("UTC", "UTC")
        )
        now = datetime.now(ZoneInfo(zone))
        text = f"The time in {place.title() if place != 'UTC' else 'UTC'} is {now:%H:%M} ({now:%A, %d %B %Y}, {zone})."
        # Simple interaction -> reply with a single Message (no Task needed).
        await event_queue.enqueue_event(
            new_text_message(text, context_id=context.context_id, task_id=context.task_id)
        )

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise NotImplementedError("Nothing long-running to cancel")


card = make_card(
    name="Time Agent",
    description="Tells the current time in a given city or country.",
    port=PORT,
    skill=AgentSkill(
        id="tell_time",
        name="Tell the time",
        description="Returns the current local time for a city or country.",
        tags=["time", "clock", "timezone", "now", "date"],
        examples=["What time is it in Tokyo?", "Current time in London"],
    ),
)
app = build_app(card, TimeAgentExecutor())

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT)
