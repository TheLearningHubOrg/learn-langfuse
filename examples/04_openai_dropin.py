"""OpenAI drop-in: change the import, keep the code. Needs OPENAI_API_KEY."""

from langfuse import get_client, propagate_attributes
from langfuse.openai import openai  # instead of: import openai

client = openai.OpenAI()

with propagate_attributes(user_id="user-17", tags=["openai-dropin"]):
    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[{"role": "user", "content": "Name one use of an LLM trace."}],
        name="explain-traces",  # Langfuse-only kwarg: observation name
        metadata={"feature": "docs-demo"},  # Langfuse-only kwarg: observation metadata
    )

print(response.choices[0].message.content)
get_client().flush()
