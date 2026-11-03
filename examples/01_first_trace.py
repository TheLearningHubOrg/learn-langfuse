"""Smallest useful trace: one decorated function calling another."""

from langfuse import get_client, observe


@observe(as_type="generation", name="fake-llm")
def fake_llm(prompt: str) -> str:
    get_client().update_current_generation(model="demo-model", usage_details={"input": 12, "output": 5})
    return prompt.upper()


@observe(name="hello-langfuse")
def main(name: str) -> str:
    return fake_llm(f"say hello to {name}")


if __name__ == "__main__":
    print(main("Ada"))
    langfuse = get_client()
    print("trace written; open the Tracing page in Langfuse")
    langfuse.flush()  # short-lived script: send buffered spans before exit
