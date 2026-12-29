"""Time agent: answers 'what time is it ...' on port 9001."""
from datetime import datetime
from zoneinfo import ZoneInfo

import uvicorn

from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import AgentSkill

from a2a_common import build_app, make_card

from llm_common import call_llm,time_llm
from commonlib import META_KEY, resolve_request_id


PORT = 9001
AGENT = "time-agent"

class TimeAgentExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        request_id, source = resolve_request_id(context)
        print("start... ", AGENT, request_id, source, context)
        query = context.get_user_input().lower()
        try:
            text = await call_llm(time_llm, query, request_id)
        except Exception as exc:
            print("failed", AGENT, request_id, repr(exc))
            text = "Sorry, I couldn't answer that right now."
        # --- Part 2: the LLM call goes here, passing request_id on.
        reply = new_text_message(text, context_id=context.context_id, task_id=context.task_id)
        reply.metadata[META_KEY] = request_id  # echo back so the caller can audit
        await event_queue.enqueue_event(reply)
        print("end... ", AGENT, request_id, source, context)
        
 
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
