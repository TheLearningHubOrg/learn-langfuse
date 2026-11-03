# Examples

Stand-alone scripts referenced from the guide. They need a Langfuse project:
copy `.env.example` to `.env`, fill in the keys, then `set -a; . ./.env; set +a`.
CI only byte-compiles them; the starter project's tests cover the same APIs offline.

| Script | Guide section | Extra dependency |
| --- | --- | --- |
| `01_first_trace.py` | 1.4 | none |
| `02_manual_observations.py` | 2.2, 2.4 | none |
| `03_distributed_trace.py` | 2.8 | none |
| `04_openai_dropin.py` | 3.1 | `pip install openai` |
| `05_langchain_handler.py` | 3.2 | `pip install langchain-openai` |
