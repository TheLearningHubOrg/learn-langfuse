"""LangChain / LangGraph: pass the Langfuse callback handler in the run config."""

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langfuse import get_client, propagate_attributes
from langfuse.langchain import CallbackHandler

handler = CallbackHandler()
chain = ChatPromptTemplate.from_template("Summarise in one line: {text}") | ChatOpenAI(model="gpt-5-mini")

with propagate_attributes(user_id="user-17", session_id="lc-demo"):
    result = chain.invoke(
        {"text": "Langfuse records traces, prompts and scores for LLM apps."},
        config={"callbacks": [handler], "run_name": "summarise"},
    )

print(result.content)
get_client().flush()
