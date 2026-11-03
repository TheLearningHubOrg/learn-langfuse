"""Continue one trace across two services by passing trace_id and parent span id.

Service A (here: the first block) puts both ids in an HTTP header or a queue
message. Service B (the second block) starts its root observation with
trace_context, so the Langfuse UI shows one tree instead of two traces.
"""

from langfuse import get_client

langfuse = get_client()

# Deterministic ids: the same seed always yields the same 32-hex trace id,
# so a job id or order id can be mapped to its trace without storing anything.
trace_id = langfuse.create_trace_id(seed="order-90210")

# --- service A -------------------------------------------------------------
with langfuse.start_as_current_observation(
    name="api-gateway", as_type="span", trace_context={"trace_id": trace_id}
) as gateway:
    outgoing = {"trace_id": gateway.trace_id, "parent_span_id": gateway.id}

# --- service B (another process in real life) ------------------------------
with langfuse.start_as_current_observation(name="fulfilment-worker", as_type="span", trace_context=outgoing) as worker:
    worker.update(output="order packed")

print("one trace:", trace_id, langfuse.get_trace_url(trace_id=trace_id))
langfuse.flush()
