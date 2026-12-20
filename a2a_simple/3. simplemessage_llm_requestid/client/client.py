"""A2A client: discover agents, pick one by query intent, delegate.

Usage:
    python client.py "What time is it in Tokyo?"
    python client.py            # runs a few demo queries
"""
import asyncio
import re
import sys

import httpx

from a2a.client import A2ACardResolver, ClientConfig, ClientFactory
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest
import uuid
from a2a.client.client import ClientCallContext

# Direct configuration is one of the discovery options. A registry would replace this list.
AGENT_URLS = ["http://127.0.0.1:9001", "http://127.0.0.1:9002"]

STOPWORDS = {"what", "is", "the", "of", "in", "a", "an", "it", "tell", "me", "current", "for"}


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower())) - STOPWORDS


def score(card, query: str) -> int:
    """Crude intent match: tag hits weigh most, then example/description overlap.

    This is the CLIENT's job. An Agent Card describes what an agent offers;
    it does not route the request for you.
    """
    q = words(query)
    total = 0
    for skill in card.skills:
        
        total += 3 * len(q & {t.lower() for t in skill.tags})
        text = " ".join([skill.name, skill.description, *skill.examples])
        total += len(q & words(text))
    return total


async def discover(http: httpx.AsyncClient):
    cards = []
    for url in AGENT_URLS:
        try:
            card = await A2ACardResolver(http, url).get_agent_card()
            cards.append((url, card))
        except Exception as exc:  # agent down or unreachable
            print(f"  ! could not fetch Agent Card from {url}: {exc}")
    return cards


async def ask(query: str) -> None:
    print(f"\nQuery: {query}")
    request_id = f"req-{uuid.uuid4().hex}"
    print(f"  Request ID: {request_id}")
    async with httpx.AsyncClient(timeout=30) as http:
        cards = await discover(http)
        if not cards:
            print("  No agents discovered.")
            return

        ranked = sorted(((score(c, query), u, c) for u, c in cards), key=lambda x: -x[0])
        
        for s, _, c in ranked:
            print(f"  score {s}: {c.name} ({c.skills[0].id})")

        best_score, _, best_card = ranked[0]
        if best_score == 0:
            print("  No discovered agent has a skill that matches this query.")
            return
        if len(ranked) > 1 and ranked[1][0] == best_score:
            print("  Ambiguous: more than one agent matches equally. Not guessing.")
            return

        print(f"  -> delegating to {best_card.name}")
        # A2A Client Setup
        factory = ClientFactory(ClientConfig(streaming=False, httpx_client=http))
        client = factory.create(best_card)

        # Build the message and attach the request ID.
        message = new_text_message(query, role=Role.ROLE_USER)
        message.metadata["request_id"] = request_id           # in the payload metadata
        request = SendMessageRequest(message=message)
        call_ctx = ClientCallContext(service_parameters={"X-Request-ID": request_id})  # as an HTTP header

        # Transmit
        async for event in client.send_message(request, context=call_ctx):
            text = get_stream_response_text(event)
            if text:
                print(f"  Answer: {text}")
            if event.HasField("message"):
                echoed = dict(event.message.metadata).get("request_id")
                print(f"  Echoed ID: {echoed} (match={echoed == request_id})")


async def main() -> None:
    queries = sys.argv[1:] or [
        "What time is it in Tokyo?",
        "What is the capital of Russia?",
        #"Tell me the current time in London",
        #"Capital of Sri Lanka",
        #"What is the weather like today?",
        #"What time is it in the capital of Finland?",
    ]
    for q in queries:
        await ask(q)


if __name__ == "__main__":
    asyncio.run(main())
