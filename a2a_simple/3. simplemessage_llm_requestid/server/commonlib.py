"""Request-ID (correlation ID) helpers for A2A executors.

Resolution order: HTTP header -> message metadata -> generate a new one.
The ID is client-supplied and therefore UNTRUSTED: it is validated before use,
and it must never be used for authorisation. It is for tracing and audit only.
"""
import logging
import re
import uuid

from a2a.server.agent_execution import RequestContext

HEADER = "x-request-id"      # HTTP header names arrive lower-cased
META_KEY = "request_id"      # key in message / reply metadata

# Letters, digits and . _ : - only, max 128 chars (prevents log/header injection).
_VALID = re.compile(r"^[A-Za-z0-9._:\-]{1,128}$")

audit = logging.getLogger("a2a.audit")


def resolve_request_id(context: RequestContext) -> tuple[str, str]:
    """Return (request_id, source) where source is header | metadata | generated."""
    candidates = []
    header_value = context.call_context.state.get("headers", {}).get(HEADER)
    if header_value:
        candidates.append((header_value, "header"))
    metadata = context.message.metadata
    if metadata and META_KEY in metadata:
        candidates.append((str(metadata[META_KEY]), "metadata"))

    for value, source in candidates:
        if _VALID.match(value):
            return value, source
        audit.warning("rejected invalid request id from %s (len=%d)", source, len(value))
    return f"srv-{uuid.uuid4().hex}", "generated"


def log_event(phase: str, agent: str, request_id: str, source: str, context: RequestContext) -> None:
    """One structured audit line per phase (start / end)."""
    audit.info(
        "%s agent=%s request_id=%s source=%s task_id=%s context_id=%s",
        phase, agent, request_id, source, context.task_id, context.context_id,
    )
