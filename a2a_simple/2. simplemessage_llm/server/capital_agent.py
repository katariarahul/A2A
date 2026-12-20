"""Capital agent: answers 'what is the capital of ...' on port 9002."""
import uvicorn

from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import AgentSkill

from a2a_common import build_app, make_card
from llm_common import call_llm

PORT = 9002

class CapitalAgentExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        query = context.get_user_input().lower()
        text = await call_llm(query)
        await event_queue.enqueue_event(
            new_text_message(text, context_id=context.context_id, task_id=context.task_id)
        )

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise NotImplementedError("Nothing long-running to cancel")


card = make_card(
    name="Capital Agent",
    description="Tells the capital city of a country.",
    port=PORT,
    skill=AgentSkill(
        id="tell_capital",
        name="Tell the capital",
        description="Returns the capital city of a given country.",
        tags=["capital", "city", "country", "geography"],
        examples=["What is the capital of France?", "Capital of Japan"],
    ),
)
app = build_app(card, CapitalAgentExecutor())

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT)
