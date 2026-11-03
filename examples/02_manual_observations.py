"""Context managers, manual end(), observation types, levels and scores."""

import time

from langfuse import get_client, propagate_attributes

langfuse = get_client()

with propagate_attributes(user_id="user-17", session_id="checkout-chat-3", tags=["demo"]):
    with langfuse.start_as_current_observation(name="plan-trip", as_type="agent", input={"city": "Lisbon"}) as agent:
        # A tool call measured with a context manager.
        with langfuse.start_as_current_observation(name="weather-api", as_type="tool", input={"city": "Lisbon"}) as t:
            t.update(output={"forecast": "sunny", "temp_c": 24})

        # start_observation() does not become "current": you must call end() yourself.
        background = langfuse.start_observation(name="warm-cache", as_type="span")
        time.sleep(0.05)
        background.update(output="cache warmed")
        background.end()

        with langfuse.start_as_current_observation(
            name="draft-itinerary",
            as_type="generation",
            model="gpt-5-mini",
            model_parameters={"temperature": 0.3},
            input=[{"role": "user", "content": "One day in Lisbon, sunny, 24C"}],
        ) as generation:
            generation.update(
                output="Morning: Alfama. Afternoon: Belem. Evening: Bairro Alto.",
                usage_details={"input": 18, "output": 14},
            )
            generation.score(name="itinerary-length-ok", value=1, data_type="BOOLEAN")

        agent.update(output="itinerary ready", level="DEFAULT")
        agent.score_trace(name="plan-quality", value=0.8, comment="demo score")

langfuse.flush()
