# Learn Langfuse 🔭

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Langfuse Python SDK](https://img.shields.io/badge/Langfuse_Python_SDK-5.1+-0A0A0A.svg?logo=python)](https://langfuse.com/docs)
[![CI](https://github.com/TheLearningHubOrg/learn-langfuse/actions/workflows/ci.yml/badge.svg)](https://github.com/TheLearningHubOrg/learn-langfuse/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/TheLearningHubOrg/learn-langfuse)](https://github.com/TheLearningHubOrg/learn-langfuse/releases)
[![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-native-purple.svg?logo=opentelemetry)](https://opentelemetry.io/)
[![LLM Observability](https://img.shields.io/badge/LLM-observability-purple.svg)](https://langfuse.com/docs/observability/overview)

**From your first trace to running Langfuse as the observability, prompt and evaluation backbone of production LLM systems.**  
Tracing with `@observe` and OpenTelemetry, generations, cost and usage, sessions and users, prompt management, scores, LLM-as-a-judge, datasets and experiments, self-hosting and the public API.

[Getting Started](#1-stage-1-llm-observability-foundations-and-the-langfuse-data-model) • [Instrumentation](#2-stage-2-instrumenting-code-with-the-python-sdk) • [Integrations](#3-stage-3-integrations-opentelemetry-and-data-hygiene) • [Prompts](#4-stage-4-prompt-management) • [Evaluation](#5-stage-5-scores-evaluation-datasets-and-experiments) • [Production](#6-stage-6-self-hosting-the-public-api-and-production-operations) • [Interview Prep](#7-stage-7-staff-langfuse-llm-observability-engineer-interview-handbook--cheatsheet)

<br/>

<a href="https://www.buymeacoffee.com/manthanank">
  <img src="public/bmc-button.svg" alt="Buy Me A Coffee" width="180">
</a>

</div>

---

**Language used in this guide: Python.** Langfuse is an LLM engineering platform, and the Python SDK is its most used client: most LLM application code (agents, RAG pipelines, evaluation jobs) is written in Python, and the Python SDK is the reference for every new Langfuse feature. The starter project is a FastAPI service tested with pytest. Where the TypeScript SDK or a raw OpenTelemetry exporter differs in an important way, the guide shows that variant next to the Python one.

## 🗺️ 7-Stage Pedagogical Roadmap

```mermaid
flowchart LR
    S1["Stage 1: Foundations and data model"] --> S2["Stage 2: Python SDK instrumentation"]
    S2 --> S3["Stage 3: Integrations and OpenTelemetry"]
    S3 --> S4["Stage 4: Prompt management"]
    S4 --> S5["Stage 5: Scores, evals and experiments"]
    S5 --> S6["Stage 6: Self-hosting and operations"]
    S6 --> M["Masterclasses M1-M3"]
    M --> S7["Stage 7: Staff Interview Handbook"]
```

| Stage | Focus Domain | Core Concepts & Engineering Outcomes |
| :--- | :--- | :--- |
| **Stage 1** | **LLM Observability Foundations and the Langfuse Data Model** | Traces, observations, sessions, users, scores; Cloud regions vs self-hosted; API keys; `pip install langfuse`; `get_client()`, `@observe`, `flush()`; how spans travel through the OpenTelemetry batch processor. Outcome: the starter service sends a four-observation trace per request. |
| **Stage 2** | **Instrumenting Code with the Python SDK** | `@observe(as_type=...)`, `start_as_current_observation`, `start_observation` + `end()`, the ten observation types, `usage_details` / `cost_details`, `propagate_attributes` (user, session, tags, metadata, environment), levels, threads and asyncio, `trace_context` and `create_trace_id(seed=...)`. Outcome: a correctly shaped trace tree for any code path, including across services. |
| **Stage 3** | **Integrations, OpenTelemetry and Data Hygiene** | `langfuse.openai` drop-in, `langfuse.langchain.CallbackHandler`, third-party OTel instrumentors and `should_export_span`, raw OTLP to `/api/public/otel`, `mask` vs `mask_otel_spans`, sampling, environments, releases, media. Outcome: framework traffic traced without hand-written spans, with PII removed before export. |
| **Stage 4** | **Prompt Management** | Text and chat prompts, versions, labels, `get_prompt(label=..., fallback=...)`, client-side caching and TTL, prompt config, linking prompts to generations, placeholders. Outcome: prompts changed and rolled back without a deploy. |
| **Stage 5** | **Scores, Evaluation, Datasets and Experiments** | Score types (NUMERIC, BOOLEAN, CATEGORICAL), `create_score`, user feedback, managed LLM-as-a-judge evaluators, annotation queues, datasets, `run_experiment` with item and run evaluators, `RegressionError` for CI gates. Outcome: every prompt or model change is compared against a dataset before it ships. |
| **Stage 6** | **Self-Hosting, the Public API and Production Operations** | v3 architecture (web, worker, Postgres, ClickHouse, Redis, S3), Docker Compose and Helm, Observations API v2, Metrics API v2, retention, RBAC, SSO, throughput and cost tuning. Outcome: a self-hosted Langfuse sized and monitored like any other production dependency. |
| **Masterclasses** | **OTel pipeline internals, CI regression gates, the support-assistant blueprint** | How a span becomes an observation, experiment-driven release gates in GitHub Actions, and the full starter project as a reference architecture. |
| **Stage 7** | **Staff Interview Handbook** | Interview Q&As on internals, trade-offs and incidents, plus a one-page cheatsheet. |

---

## 🆕 Langfuse Versions, What's New & Migration

Langfuse versions two things separately: the **platform** (the server you use on Langfuse Cloud or self-host) and the **SDKs**. This guide targets the Python SDK 5.x line (5.1 at the time of writing) against current Langfuse Cloud or a current self-hosted v3 deployment.

### V.1 Release Timeline

```mermaid
timeline
    title Langfuse releases that shape this guide
    section 2023
      Launch (YC W23) : Open-source tracing and prompt management, Postgres-only backend
    section Platform v3 (Dec 2024)
      ClickHouse, Redis and S3 : Async ingestion through a worker, scales to high event volumes
    section Python SDK v3 (2025)
      OpenTelemetry-based SDK : get_client, observe, context-managed spans
    section June 2025
      Remaining product features MIT : LLM-as-a-judge, annotation queues, playground in the open-source build
    section Python SDK v4 (Mar 2026)
      Rewrite : start_as_current_observation(as_type=...), propagate_attributes, observations-first reads
    section Python SDK v5 (current stable)
      5.1 : Experiment runner with RegressionError, mask_otel_spans, export filters
```

### V.2 Compatibility Matrix

| Component | Version line | Python / runtime | Notes |
| --- | --- | --- | --- |
| Python SDK `langfuse` | 5.x (current stable) | Python >= 3.11 | Built on `opentelemetry-sdk` >= 1.45. This guide is verified against 5.1.0. |
| Python SDK `langfuse` | 4.x | see its release notes | Same tracing API as 5.x for everything in Stages 1-3. |
| Python SDK `langfuse` | 3.x | see its release notes | First OpenTelemetry release. Uses `start_as_current_span` / `start_as_current_generation` and `update_current_trace`. |
| Python SDK `langfuse` | 2.x | any | Legacy `langfuse.trace()` / `trace.span()` client and `langfuse_context`. Deprecated; do not use for new code. |
| TypeScript SDK `@langfuse/*` | current stable | Node.js 20+ | Split packages: `@langfuse/tracing`, `@langfuse/otel`, `@langfuse/client`. |
| Platform (self-hosted) | v3 | Docker / Kubernetes | Needs Postgres, ClickHouse, Redis or Valkey, and S3-compatible storage. |
| Platform (Cloud) | managed | n/a | EU (`cloud.langfuse.com`), US (`us.cloud.langfuse.com`) and other regional endpoints. |

### V.3 What's New in Current Stable

#### One method for every observation type

The 3.x client had a method per type. The current SDK has one entry point and an `as_type` argument, which also unlocks the agent-oriented types (`agent`, `tool`, `chain`, `retriever`, `embedding`, `evaluator`, `guardrail`).

```python
# Before (SDK 3.x)
with langfuse.start_as_current_span(name="handle-request") as span:
    with langfuse.start_as_current_generation(name="llm", model="gpt-5-mini") as gen:
        gen.update(output="...")
```

```python
# After (SDK 4.x / 5.x)
with langfuse.start_as_current_observation(name="handle-request", as_type="agent") as span:
    with langfuse.start_as_current_observation(name="llm", as_type="generation", model="gpt-5-mini") as gen:
        gen.update(output="...")
```

#### `propagate_attributes` replaces `update_current_trace` for trace dimensions

User, session, tags, trace name, version, environment and small metadata are now OpenTelemetry attributes that every span in the context carries. Aggregations (cost per user, filters by session) only count observations that carry the attribute, so set them at the top of the request.

```python
# Before (SDK 3.x): set once on the trace, after the fact
langfuse.update_current_trace(user_id="u-1", session_id="s-1", tags=["support"])
```

```python
# After: set before the work starts; every child span inherits it
from langfuse import propagate_attributes

with propagate_attributes(user_id="u-1", session_id="s-1", tags=["support"]):
    handle_request()
```

#### `base_url` replaces `host`

`LANGFUSE_BASE_URL` / `base_url=` is the current name. `LANGFUSE_HOST` / `host=` still work but are deprecated.

```bash
# Before
export LANGFUSE_HOST="https://cloud.langfuse.com"
# After
export LANGFUSE_BASE_URL="https://cloud.langfuse.com"
```

#### Experiments as a first-class SDK feature

`langfuse.run_experiment(...)` runs a task over local data or a Langfuse dataset, traces every item, runs item-level and run-level evaluators, and returns a result you can gate CI on. Stage 5 covers it.

```python
# Before: loop over dataset items yourself and link each trace to a run
for item in dataset.items:
    ...

# After
result = langfuse.run_experiment(name="support-v2", data=dataset.items, task=answer, evaluators=[exact_match])
print(result.format())
```

#### Export-stage masking and filtering

`mask=` still runs on data you set through the SDK. `mask_otel_spans=` is new and runs on the final OpenTelemetry batch, which is the only place you can scrub attributes written by third-party instrumentation. `should_export_span=` decides which spans leave the process at all (Stage 3.3 and 3.5).

### V.4 Migration Guide (SDK 2.x / 3.x → current stable)

```bash
# 1. Upgrade the package (Python >= 3.11 for 5.x)
pip install --upgrade "langfuse>=5.1,<6"

# 2. Find the APIs that changed
grep -rnE "start_as_current_(span|generation)|update_current_trace|langfuse_context|\.trace\(|LANGFUSE_HOST" --include='*.py' .
```

| Old code | Current code |
| --- | --- |
| `from langfuse.decorators import observe, langfuse_context` (2.x) | `from langfuse import observe, get_client` |
| `langfuse.trace(name=...)` then `trace.span(...)` (2.x) | `langfuse.start_as_current_observation(name=..., as_type="span")` |
| `start_as_current_span(...)` (3.x) | `start_as_current_observation(..., as_type="span")` |
| `start_as_current_generation(...)` (3.x) | `start_as_current_observation(..., as_type="generation")` |
| `update_current_trace(user_id=..., session_id=..., tags=...)` | `with propagate_attributes(user_id=..., session_id=..., tags=...):` |
| `langfuse.score(...)` (2.x) | `langfuse.create_score(...)`, `span.score(...)`, `span.score_trace(...)` |
| `LANGFUSE_HOST` | `LANGFUSE_BASE_URL` |
| `GET /api/public/traces` for reads | `GET /api/public/v2/observations` (Observations API v2) |

Migrate in this order: package and env vars, then decorators (they rarely change), then manual spans, then trace attributes. Deploy behind `LANGFUSE_SAMPLE_RATE=0.1` first and compare trace shapes in the UI before going to 100%.

### V.5 Deprecations & Breaking Changes

| Version | Deprecated / removed | Replacement | What breaks and how to fix it |
| --- | --- | --- | --- |
| SDK 3.0 | 2.x `Langfuse.trace()` client, `langfuse_context` | OpenTelemetry client, `get_client()` | Imports from `langfuse.decorators` fail. Switch to `from langfuse import observe, get_client`. |
| SDK 3.0 | Random UUID trace ids | W3C ids: 32 hex trace id, 16 hex span id | Code that stored UUID trace ids must use `create_trace_id()` or `get_current_trace_id()`. |
| SDK 4.0 | `start_as_current_span`, `start_as_current_generation` | `start_as_current_observation(as_type=...)` | `AttributeError` on the client. Rename the call and add `as_type`. |
| SDK 4.0 | `update_current_trace` for user, session, tags | `propagate_attributes` | Attributes set late miss earlier spans; wrap the request instead. |
| Current SDK | `host=` / `LANGFUSE_HOST` | `base_url=` / `LANGFUSE_BASE_URL` | Still read as a fallback; rename to keep working after its removal. |
| SDK 5.x | Interpreters older than 3.11 | Python >= 3.11 | `pip` will not resolve 5.x on an older interpreter and silently picks an older SDK; upgrade Python or pin the major you test against. |
| Platform | Reads from `/api/public/traces` | Observations API v2, Metrics API v2 | Legacy read endpoints can lag ingestion by minutes; move dashboards and exports to v2. |

---

## 📋 Table of Contents

- [🆕 Versions, What's New & Migration](#-langfuse-versions-whats-new--migration)
- [1. Stage 1: LLM Observability Foundations and the Langfuse Data Model](#1-stage-1-llm-observability-foundations-and-the-langfuse-data-model)
  - [1.1 Why LLM Applications Need Their Own Observability](#11-why-llm-applications-need-their-own-observability)
  - [1.2 The Langfuse Data Model](#12-the-langfuse-data-model)
  - [1.3 Langfuse Cloud vs Self-Hosted, Projects and API Keys](#13-langfuse-cloud-vs-self-hosted-projects-and-api-keys)
  - [1.4 Installing the SDK and Sending a First Trace](#14-installing-the-sdk-and-sending-a-first-trace)
  - [1.5 Running the Starter Project](#15-running-the-starter-project)
  - [1.6 Line-by-Line: the Starter's Request Path](#16-line-by-line-the-starters-request-path)
  - [1.7 How Spans Leave Your Process](#17-how-spans-leave-your-process)
  - [1.8 Configuration Reference](#18-configuration-reference)
  - [1.9 Reading a Trace in the UI](#19-reading-a-trace-in-the-ui)
  - [1.10 Pitfalls](#110-pitfalls)
  - [1.11 Best Practices](#111-best-practices)
  - [1.12 Hands-on Exercise](#112-hands-on-exercise)
- [2. Stage 2: Instrumenting Code with the Python SDK](#2-stage-2-instrumenting-code-with-the-python-sdk)
  - [2.1 The `@observe` Decorator](#21-the-observe-decorator)
  - [2.2 Context Managers and Manual Observations](#22-context-managers-and-manual-observations)
  - [2.3 Choosing Observation Types](#23-choosing-observation-types)
  - [2.4 Generations: Model, Usage, Cost and Time to First Token](#24-generations-model-usage-cost-and-time-to-first-token)
  - [2.5 Trace Attributes with `propagate_attributes`](#25-trace-attributes-with-propagate_attributes)
  - [2.6 Context Propagation: Threads, asyncio and Background Work](#26-context-propagation-threads-asyncio-and-background-work)
  - [2.7 Errors, Levels and Status Messages](#27-errors-levels-and-status-messages)
  - [2.8 Distributed Tracing and Deterministic Trace IDs](#28-distributed-tracing-and-deterministic-trace-ids)
  - [2.9 Scores from Code](#29-scores-from-code)
  - [2.10 Testing Instrumentation with an In-Memory Exporter](#210-testing-instrumentation-with-an-in-memory-exporter)
  - [2.11 Pitfalls](#211-pitfalls)
  - [2.12 Best Practices](#212-best-practices)
  - [2.13 Hands-on Exercise](#213-hands-on-exercise)
- [3. Stage 3: Integrations, OpenTelemetry and Data Hygiene](#3-stage-3-integrations-opentelemetry-and-data-hygiene)
  - [3.1 The OpenAI Drop-in](#31-the-openai-drop-in)
  - [3.2 LangChain and LangGraph](#32-langchain-and-langgraph)
  - [3.3 Third-Party OpenTelemetry Instrumentation and Export Filters](#33-third-party-opentelemetry-instrumentation-and-export-filters)
  - [3.4 Sending OTLP Directly from Any Language](#34-sending-otlp-directly-from-any-language)
  - [3.5 Masking PII: `mask` and `mask_otel_spans`](#35-masking-pii-mask-and-mask_otel_spans)
  - [3.6 Sampling, Environments and Releases](#36-sampling-environments-and-releases)
  - [3.7 Multi-modal Inputs and Media](#37-multi-modal-inputs-and-media)
  - [3.8 The TypeScript SDK in Brief](#38-the-typescript-sdk-in-brief)
  - [3.9 Pitfalls](#39-pitfalls)
  - [3.10 Best Practices](#310-best-practices)
  - [3.11 Hands-on Exercise](#311-hands-on-exercise)
- [4. Stage 4: Prompt Management](#4-stage-4-prompt-management)
  - [4.1 Text and Chat Prompts, Versions and Labels](#41-text-and-chat-prompts-versions-and-labels)
  - [4.2 Fetching, Caching and Fallbacks](#42-fetching-caching-and-fallbacks)
  - [4.3 Linking Prompts to Generations](#43-linking-prompts-to-generations)
  - [4.4 Promotion, Rollback and Change Control](#44-promotion-rollback-and-change-control)
  - [4.5 Pitfalls](#45-pitfalls)
  - [4.6 Best Practices](#46-best-practices)
  - [4.7 Hands-on Exercise](#47-hands-on-exercise)
- [5. Stage 5: Scores, Evaluation, Datasets and Experiments](#5-stage-5-scores-evaluation-datasets-and-experiments)
  - [5.1 Scores: the Common Currency](#51-scores-the-common-currency)
  - [5.2 Online Evaluation: LLM-as-a-Judge in Langfuse](#52-online-evaluation-llm-as-a-judge-in-langfuse)
  - [5.3 Datasets and Experiments](#53-datasets-and-experiments)
  - [5.4 Building Datasets from Production](#54-building-datasets-from-production)
  - [5.5 Pitfalls](#55-pitfalls)
  - [5.6 Best Practices](#56-best-practices)
  - [5.7 Hands-on Exercise](#57-hands-on-exercise)
- [6. Stage 6: Self-Hosting, the Public API and Production Operations](#6-stage-6-self-hosting-the-public-api-and-production-operations)
  - [6.1 The v3 Architecture](#61-the-v3-architecture)
  - [6.2 Running It: Docker Compose and Kubernetes](#62-running-it-docker-compose-and-kubernetes)
  - [6.3 Reading Data Back: Observations API v2 and Metrics API v2](#63-reading-data-back-observations-api-v2-and-metrics-api-v2)
  - [6.4 Sizing, Retention and Access Control](#64-sizing-retention-and-access-control)
  - [6.5 Pitfalls](#65-pitfalls)
  - [6.6 Best Practices](#66-best-practices)
  - [6.7 Hands-on Exercise](#67-hands-on-exercise)
- [M1. Masterclass: How a Span Becomes an Observation](#m1-masterclass-how-a-span-becomes-an-observation)
  - [M1.1 How It Works Internally](#m11-how-it-works-internally)
  - [M1.2 Worked Example: Inspecting the Wire Format](#m12-worked-example-inspecting-the-wire-format)
  - [M1.3 Trade-offs](#m13-trade-offs)
  - [M1.4 Production Checklist](#m14-production-checklist)
- [M2. Masterclass: Experiment-Driven Release Gates](#m2-masterclass-experiment-driven-release-gates)
  - [M2.1 How It Works Internally](#m21-how-it-works-internally)
  - [M2.2 Worked Example](#m22-worked-example)
  - [M2.3 Trade-offs](#m23-trade-offs)
  - [M2.4 Production Checklist](#m24-production-checklist)
- [M3. Masterclass: Blueprint: the Instrumented Support Assistant](#m3-masterclass-blueprint-the-instrumented-support-assistant)
  - [M3.1 Architecture](#m31-architecture)
  - [M3.2 Worked Example: Request to Dashboard](#m32-worked-example-request-to-dashboard)
  - [M3.3 Trade-offs](#m33-trade-offs)
  - [M3.4 Production Checklist](#m34-production-checklist)
- [7. Stage 7: Staff Langfuse LLM Observability Engineer Interview Handbook & Cheatsheet](#7-stage-7-staff-langfuse-llm-observability-engineer-interview-handbook--cheatsheet)
  - [7.1 Core Concepts (Q1-Q6)](#71-core-concepts-q1-q6)
  - [7.2 Internals & Performance (Q7-Q10)](#72-internals--performance-q7-q10)
  - [7.3 Architecture & Design (Q11-Q13)](#73-architecture--design-q11-q13)
  - [7.4 Scenario & Debugging Questions (Q14-Q20)](#74-scenario--debugging-questions-q14-q20)
  - [7.5 Staff Cheatsheet](#75-staff-cheatsheet)
- [🧪 Example Projects](#-example-projects)
- [📝 Cheat Sheets](#-cheat-sheets)
- [📚 Resources](#-resources)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)
- [🙏 Acknowledgments](#-acknowledgments)
- [🌐 Connect with me](#-connect-with-me)
- [☕ Support](#-support)

---

## 1. Stage 1: LLM Observability Foundations and the Langfuse Data Model

This stage explains what Langfuse records, how its objects relate, and how data gets from your process to the server. Prerequisites: Python 3.12+, basic FastAPI or any web framework, and an idea of what an LLM call is. Afterwards you can run the starter service, send traces to Langfuse Cloud or a local instance, and read a trace tree with its cost, latency and inputs.

```mermaid
flowchart LR
    subgraph App["Your process"]
        Code["Application code"] --> SDK["Langfuse SDK: observe, start_as_current_observation"]
        SDK --> OTel["OpenTelemetry TracerProvider"]
        OTel --> BSP["Batch span processor"]
    end
    BSP -- "OTLP over HTTP, Basic auth" --> API["Langfuse /api/public/otel"]
    SDK -- "scores, prompts, datasets" --> REST["Langfuse public REST API"]
    API --> Store["Trace store"]
    REST --> Store
    Store --> UI["Web UI: traces, sessions, dashboards"]
```

### 1.1 Why LLM Applications Need Their Own Observability

A classic APM tool tells you that `POST /ask` took 2.4 seconds and returned 200. For an LLM feature that is the least interesting part. The questions you need answered are about content and money: which prompt version produced this answer, what the retriever returned, how many tokens the call used, what it cost, whether the answer was grounded, and which users see bad answers most often.

| Question | Classic APM (latency, errors, traces) | LLM observability (Langfuse) |
| --- | --- | --- |
| Is the endpoint slow? | Yes: spans and percentiles | Yes: same spans, plus time to first token per generation |
| What did the model see and say? | Usually not captured, payloads are too big | Full input and output per observation, with masking |
| How much did this request cost? | No | Token usage and USD cost per generation, rolled up per trace, user, model |
| Which prompt version was live? | No | Generations link to a prompt name and version |
| Was the answer good? | No | Scores from users, code, LLM judges and human annotators |
| Did quality regress after a change? | No | Datasets and experiments compare runs item by item |

Langfuse is not a replacement for your APM. Run both: APM for infrastructure health, Langfuse for what happens inside the LLM part of a request. Because the Langfuse SDK is built on OpenTelemetry, the two can share trace ids, and one request can be followed from the load balancer down to a single token count.

The second reason is non-determinism. A web handler that returns the wrong JSON fails the same way every time and a unit test catches it. An LLM feature can return a confident, wrong answer for one user in a hundred, and you only see it if you keep the input, the output and some measure of quality for every request. That record is what Langfuse stores.

### 1.2 The Langfuse Data Model

Everything in Langfuse hangs off a small set of objects. Learn these names; the UI, the SDK and the API all use them.

```mermaid
erDiagram
    PROJECT ||--o{ TRACE : contains
    PROJECT ||--o{ PROMPT : versions
    PROJECT ||--o{ DATASET : holds
    SESSION ||--o{ TRACE : groups
    USER ||--o{ TRACE : "user_id on"
    TRACE ||--|{ OBSERVATION : "root and children"
    OBSERVATION ||--o{ OBSERVATION : "parent of"
    TRACE ||--o{ SCORE : "scored by"
    OBSERVATION ||--o{ SCORE : "scored by"
    PROMPT ||--o{ OBSERVATION : "linked from generation"
    DATASET ||--o{ DATASET_ITEM : has
    DATASET_ITEM ||--o{ TRACE : "experiment run"
```

| Object | What it is | Identified by | Typical source |
| --- | --- | --- | --- |
| **Trace** | One end-to-end operation: an HTTP request, a job, one agent run | 32-hex trace id (W3C) | The first observation you open |
| **Observation** | A timed step inside a trace. Types: `span`, `generation`, `event`, `agent`, `tool`, `chain`, `retriever`, `embedding`, `evaluator`, `guardrail` | 16-hex span id | `@observe`, `start_as_current_observation` |
| **Generation** | An observation of type `generation`: one model call, with `model`, `usage_details`, `cost_details`, `model_parameters`, linked prompt | span id | LLM calls, integrations |
| **Session** | A group of traces that belong together, such as one chat thread | your `session_id` string | `propagate_attributes(session_id=...)` |
| **User** | The end user a trace belongs to | your `user_id` string | `propagate_attributes(user_id=...)` |
| **Score** | A named value attached to a trace, an observation, a session or a dataset run. Types NUMERIC, BOOLEAN, CATEGORICAL (plus TEXT and CORRECTION for annotations) | score id | Users, code, LLM judges, annotators |
| **Prompt** | A named, versioned template with labels such as `production` | name + version | Prompt management (Stage 4) |
| **Dataset / item / run** | Test inputs with expected outputs, and the traces produced when you run your app over them | names and ids | Experiments (Stage 5) |

Three rules follow from this model:

1. **The trace is implicit.** You never "create a trace" in the current SDK. The first observation without a parent becomes the root, and the trace takes its name, input, output, user and session from it.
2. **Trace attributes live on observations.** `user_id`, `session_id`, `tags` and metadata are attributes on each span. A filter like "cost by user" only counts observations that carry the user id, which is why Stage 2 sets them before the work starts.
3. **Scores are separate records.** A score points at a trace or observation by id. It can arrive seconds or days after the trace (a thumbs-down tomorrow, a judge run tonight), so scoring is decoupled from tracing.

### 1.3 Langfuse Cloud vs Self-Hosted, Projects and API Keys

Langfuse is open source (MIT for the core; enterprise add-ons such as SCIM and audit logs live in a separate licensed folder). You can use the managed Cloud or run the same code yourself.

| | Langfuse Cloud | Self-hosted |
| --- | --- | --- |
| Setup time | Minutes: sign up, create a project | One `docker compose up` locally; a day or more for production (Stage 6) |
| Data location | Region you pick: EU (`https://cloud.langfuse.com`), US (`https://us.cloud.langfuse.com`) and others | Your network, your buckets |
| Operations | Managed upgrades, backups, scaling | You run Postgres, ClickHouse, Redis, S3 and two Langfuse containers |
| Cost model | Usage-based plans with a free tier | Infrastructure plus your time |
| Good for | Most teams, fast start | Strict data residency, air-gapped networks, very high volume with in-house ops |

Data is organised as **organisation → project**. Every project has its own traces, prompts, datasets and API keys. Create a key pair under *Project settings → API keys*:

- **Public key** (`pk-lf-...`): identifies the project. Used as the Basic-auth username.
- **Secret key** (`sk-lf-...`): authenticates. Used as the Basic-auth password. Treat it like a database password: it can read every trace in the project through the public API.

Use one project per application per environment tier that must be isolated (for example a separate project for production if developers should not read production prompts), and use the `environment` attribute (Stage 3.6) to separate dev, staging and prod inside a project when isolation is not required.

To run Langfuse locally for this guide:

```bash
git clone https://github.com/langfuse/langfuse.git
cd langfuse
docker compose up -d
# UI on http://localhost:3000. Sign up, create an organisation and a project, copy the keys.
```

### 1.4 Installing the SDK and Sending a First Trace

```bash
python -m venv .venv
. .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install "langfuse>=5.1,<6"

export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_SECRET_KEY="sk-lf-..."
export LANGFUSE_BASE_URL="https://cloud.langfuse.com"   # or http://localhost:3000
```

`examples/01_first_trace.py`:

```python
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
```

| Line / API | Role | What happens at runtime |
| :--- | :--- | :--- |
| `@observe(name="hello-langfuse")` | Wraps `main` in a span | On call, opens an OTel span; since no span is active, it becomes the trace root. Arguments are serialised as input, the return value as output. |
| `@observe(as_type="generation", ...)` | Wraps `fake_llm` as a generation | Opens a child span of `hello-langfuse` (OTel context is a `contextvar`), typed `generation`. |
| `get_client()` | Finds the process client | Returns the singleton built from `LANGFUSE_*` env vars, creating it on first use. |
| `update_current_generation(...)` | Adds model and token usage | Sets attributes on the active generation. Langfuse infers USD cost from the model name if it knows the model. |
| `langfuse.flush()` | Drains the export queue | Blocks until buffered spans and scores are sent. Without it a script can exit before the background thread exports anything. |

Run it with `python examples/01_first_trace.py`. In the UI under *Tracing* you see one trace named `hello-langfuse` with one child generation. `demo-model` is not in the model-price table, so cost shows as zero; Stage 2.4 covers custom pricing.

### 1.5 Running the Starter Project

The repository root is a small FastAPI support assistant for a fictional notes app, Quillpad. It retrieves help-center articles, builds a prompt, calls a deterministic fake LLM (so it runs without any model API key), redacts PII from the answer and scores the result. Every request produces this trace:

```mermaid
flowchart TD
    R["support-request (agent): input question, output answer and sources"] --> A["retrieve-docs (retriever): top-2 articles"]
    R --> G["generate-answer (generation): model, usage, cost, prompt link"]
    R --> GR["output-guardrail (guardrail): WARNING level if it redacted"]
    R -. "scores via create_score" .-> S1["groundedness NUMERIC on the generation"]
    R -. "scores via create_score" .-> S2["cites-sources BOOLEAN on the trace"]
    R -. "scores via create_score" .-> S3["answer-type CATEGORICAL on the trace"]
```

```text
app/
  config.py         Settings from env (keys, base URL, environment, release, sample rate)
  observability.py  build_langfuse(): the one client per process; score sinks
  pipeline.py       SupportAssistant.answer(): the traced request path
  main.py           FastAPI factory: /health, /ask, /feedback
  masking.py        mask() passed to the SDK: emails, card numbers, keys, phones
  pricing.py        usage_details() and cost_details() for private models
  prompts.py        {{variable}} templates, Langfuse fetch with local fallback
  retriever.py      keyword retriever over data/kb.json
  llm.py            FakeLLM: deterministic answers with citations
  evaluators.py     groundedness, cites_sources, answer_type
tests/              pytest; spans captured by an in-memory OpenTelemetry exporter
examples/           stand-alone scripts used in the README
```

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q                                   # 34 tests, no network needed

# Without keys: tracing is off, the API still works
uvicorn --factory app.main:create_app --port 8000

# With keys: every request becomes a trace
cp .env.example .env                        # fill in the keys
set -a; . ./.env; set +a
uvicorn --factory app.main:create_app --port 8000

curl -s localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question":"How do refunds work?","user_id":"u-1","session_id":"chat-1"}'
```

The response includes the `trace_id`, so a client can attach feedback later:

```bash
curl -s localhost:8000/feedback -H 'content-type: application/json' \
  -d '{"trace_id":"<trace_id from /ask>","helpful":false,"comment":"wrong plan"}'
```

Docker runs the same thing on port 8000 as a non-root user:

```bash
docker build -t learn-langfuse .
docker run --rm -p 8000:8000 --env-file .env learn-langfuse
```

### 1.6 Line-by-Line: the Starter's Request Path

`app/observability.py` builds the client once:

```python
def build_langfuse(settings: Settings, **overrides: Any) -> Langfuse:
    enabled = settings.tracing_configured or "span_exporter" in overrides
    return Langfuse(
        public_key=settings.public_key or "pk-lf-disabled",
        secret_key=settings.secret_key or "sk-lf-disabled",
        base_url=settings.base_url,
        environment=settings.environment,
        release=settings.release,
        sample_rate=settings.sample_rate,
        tracing_enabled=enabled,
        mask=mask,
        **overrides,
    )
```

| Line / API | Role | What happens at runtime |
| :--- | :--- | :--- |
| `Langfuse(...)` | Creates the client | Registers a resource manager keyed by the public key. Later `Langfuse(...)` or `get_client()` calls with the same key reuse it, including its exporter. |
| placeholder keys + `tracing_enabled=False` | Quiet disabled mode | With no keys at all, `get_client()` inside `@observe` would build a fresh keyless client per call and log an authentication warning each time. Registering one disabled client avoids that. |
| `environment`, `release` | Default dimensions | Every span gets `langfuse.environment` and `langfuse.release`, so the UI can filter `production` and compare releases. |
| `sample_rate` | Head sampling | A trace is kept or dropped as a whole at its root, so trees are never partial. |
| `mask=mask` | PII redaction | Called on every input, output and metadata value set through the SDK, before serialisation. |
| `**overrides` | Test seam | Tests pass `span_exporter=InMemorySpanExporter()` and their own `TracerProvider`. |

`app/pipeline.py` is the request path:

```python
def answer(self, question: str, *, user_id: str | None = None, session_id: str | None = None) -> AnswerResult:
    lf = self.langfuse
    with propagate_attributes(
        user_id=user_id, session_id=session_id, tags=["support"], trace_name="support-request"
    ):
        with lf.start_as_current_observation(
            name="support-request", as_type="agent", input={"question": question}
        ) as root:
            hits = retrieve_docs(question, self.docs)
            docs = [Doc(id=h["id"], title=h["title"], text=h["text"]) for h in hits]
            context = "\n".join(f"[{d.id}] {d.text}" for d in docs) or "(no matching articles)"
            prompt = resolve_prompt(
                "support-answer", self.prompt_source, product="Quillpad", context=context, question=question
            )

            with lf.start_as_current_observation(
                name="generate-answer",
                as_type="generation",
                model=self.llm.model,
                model_parameters={"temperature": 0.0},
                input=[{"role": "user", "content": prompt.text}],
                prompt=prompt.client,
            ) as generation:
                completion = self.llm.complete(prompt.text, docs)
                usage = usage_details(prompt.text, completion.text)
                generation.update(
                    output=completion.text,
                    usage_details=usage,
                    cost_details=cost_details(completion.model, usage),
                    metadata={"finish_reason": completion.finish_reason, "prompt_fallback": prompt.is_fallback},
                )

            answer = output_guardrail(completion.text)
            sources = [d.id for d in docs]
            root.update(output={"answer": answer, "sources": sources})
            # An unsampled trace still has an id but is never exported; do not hand it out.
            trace_id = lf.get_current_trace_id() if trace.get_current_span().is_recording() else None
            generation_id = generation.id
    ...
```

| Line / API | Role | What happens at runtime |
| :--- | :--- | :--- |
| `propagate_attributes(...)` | Trace dimensions | Puts user, session, tags and trace name in the OTel context. Every span started inside carries them. |
| `start_as_current_observation(as_type="agent")` | Root observation | Starts a span and makes it current; on `with` exit it ends the span, even if an exception is raised (the OTel span status is then `ERROR`). |
| `retrieve_docs(...)` | `@observe(as_type="retriever")` | A child span whose input is the call arguments and output the returned list. |
| `prompt=prompt.client` | Prompt link | When the prompt came from Langfuse, the generation records its name and version. For the local fallback it is `None`, so no false link is made. |
| `generation.update(usage_details=..., cost_details=...)` | Tokens and money | Explicit cost overrides Langfuse's inferred cost. Keys `input`, `output`, `total` match the UI columns. |
| `lf.get_current_trace_id()` | Correlation id | The 32-hex id returned to the client and used for `/feedback`. `None` when tracing is disabled. |
| `trace.get_current_span().is_recording()` | Sampling check | With `sample_rate < 1`, a dropped trace still has an id. Checking that the span records keeps the API from returning ids that point at nothing. |
| `generation.id` | Observation id | Lets the groundedness score attach to the generation rather than to the whole trace. |

The scores are sent after the `with` blocks close. Scoring never blocks the trace and a failure in a score sink cannot change the answer.

### 1.7 How Spans Leave Your Process

The SDK never sends data on the request thread. It hands finished spans to an OpenTelemetry `BatchSpanProcessor`, which exports them from a background thread.

```mermaid
sequenceDiagram
    autonumber
    participant H as Request handler
    participant S as Langfuse SDK
    participant Q as Batch span processor queue
    participant E as OTLP exporter thread
    participant L as Langfuse API
    H->>S: start_as_current_observation(support-request)
    S->>S: mask() and serialise attributes
    H->>S: exit with-block (span ends)
    S->>Q: enqueue finished span (non-blocking)
    Note over Q: waits for flush_at spans or flush_interval seconds
    Q->>E: batch of spans
    E->>L: POST /api/public/otel/v1/traces (gzip, Basic auth)
    L-->>E: 200
    Note over H,L: flush() blocks until the queue is empty, shutdown() also stops the threads
```

Three consequences:

- **Latency cost is small and constant.** Serialising attributes and appending to a queue costs microseconds per span. Network time is off the request path.
- **Short-lived processes lose data unless they flush.** Scripts, CLI tools, serverless functions and Celery tasks must call `langfuse.flush()` (or `shutdown()` at exit). The starter calls `client.shutdown()` in the FastAPI lifespan.
- **Delivery is not visibility.** `flush()` returns when the server accepted the batch. The trace appears in the UI and the read APIs after server-side processing, usually seconds, longer under load. Tests that read back through the API must poll with a deadline instead of sleeping a fixed time.

### 1.8 Configuration Reference

Every constructor argument has an environment variable. Prefer env vars in deployed code so the same image runs everywhere.

| Variable | Default | Purpose |
| --- | --- | --- |
| `LANGFUSE_PUBLIC_KEY` | none | Project public key. Without it the client is disabled. |
| `LANGFUSE_SECRET_KEY` | none | Project secret key. |
| `LANGFUSE_BASE_URL` | `https://cloud.langfuse.com` | Region or self-hosted URL. `LANGFUSE_HOST` is the deprecated alias. |
| `LANGFUSE_TRACING_ENABLED` | `true` | `false` turns tracing off without code changes. |
| `LANGFUSE_TRACING_ENVIRONMENT` | `default` | Environment label: lowercase letters, digits, `-`, `_`; must not start with `langfuse`. |
| `LANGFUSE_RELEASE` | auto-detected from common CI vars | Release or git SHA for comparing versions. |
| `LANGFUSE_SAMPLE_RATE` | `1.0` | Fraction of traces kept, 0.0 to 1.0. |
| `LANGFUSE_FLUSH_AT` | `512` | Spans per export batch. |
| `LANGFUSE_FLUSH_INTERVAL` | `5` | Seconds between exports. |
| `LANGFUSE_TIMEOUT` | `5` | Seconds for API requests. |
| `LANGFUSE_DEBUG` | `false` | Verbose SDK logging; use when traces do not appear. |
| `LANGFUSE_OBSERVE_DECORATOR_IO_CAPTURE_ENABLED` | `true` | `false` stops `@observe` capturing arguments and return values globally. |
| `LANGFUSE_PROMPT_CACHE_DEFAULT_TTL_SECONDS` | `60` | Prompt cache TTL (Stage 4). |
| `LANGFUSE_MEDIA_UPLOAD_ENABLED` | `true` | Upload base64 media as attachments instead of inlining it. |
| `LANGFUSE_OTEL_COMPRESSION` | `gzip` | `none` to send uncompressed batches. |

Check the connection once at startup in development (it makes a network call, so not in a hot path):

```python
from langfuse import get_client

assert get_client().auth_check(), "Langfuse keys or base URL are wrong"
```

### 1.9 Reading a Trace in the UI

Open *Tracing*, pick a `support-request` trace and read it top to bottom:

| Panel | What to look at | What it tells you |
| --- | --- | --- |
| Tree | Order and nesting of `retrieve-docs`, `generate-answer`, `output-guardrail` | Whether your code ran the steps you think it did. Siblings that should be nested point to lost context (Stage 2.6). |
| Timeline | Bar lengths and gaps | Where time goes. A gap between two children is untraced work. |
| Generation detail | Model, parameters, input messages, output, usage, cost | The exact text the model saw. Most "the model is wrong" bugs are "the prompt was wrong". |
| Level and status | `WARNING` on the guardrail | The guardrail changed the output; filter on level to find them all. |
| Scores | groundedness, cites-sources, answer-type, user-feedback | Quality signals next to the evidence. |
| Session and user links | `chat-1`, `u-1` | Jump to the whole conversation or everything this user did. |

Filters you will use daily: `environment = production`, `level = ERROR`, tag `support`, score `user-feedback = 0`, latency above p95, cost above a threshold. Save them as views for the team.

### 1.10 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| No `flush()` in a script or serverless handler | Script prints output, nothing appears in Langfuse | Call `get_client().flush()` before exit, or `shutdown()` in an exit hook. |
| Keys from one project, base URL of another region | `LANGFUSE_DEBUG=true` shows `401` from the OTLP exporter | Keys are per region and per project. Match `LANGFUSE_BASE_URL` to where the project lives. |
| No keys in the environment | Log line `Authentication error: Langfuse client initialized without public_key. Client will be disabled.` | Set both keys, or register an explicitly disabled client as the starter does. |
| Building the client at import time in a module the tests import | Tests and app construct clients with different keys; `@observe` logs `multiple langfuse clients are instantiated` and skips tracing | Build the client in a factory (`uvicorn --factory`), and in tests create exactly one client before the app. |
| Expecting a trace object | Searching for `langfuse.trace()` in the current SDK | Traces are implicit; open a root observation. |
| Reading a trace right after `flush()` | API returns nothing; test flakes | Ingestion is asynchronous. Poll with a deadline. |
| Self-hosted URL with a trailing path | Exporter posts to `.../api/public/otel/...` under the wrong prefix and gets `404` | Set the base URL to the origin only, for example `https://langfuse.internal.example`. |

### 1.11 Best Practices

- **One client per process, built at startup**: the SDK is a per-key singleton, and building it in one place keeps config consistent.
- **Configure through env vars**: the same container image then runs in dev, staging and prod with different projects or environments.
- **Return the trace id to the caller**: it is the join key for user feedback, support tickets and log lines.
- **Name observations after the step, not the function**: `retrieve-docs` stays stable when you rename `search_kb_v2`.
- **Keep Langfuse off the critical path**: never block a request on a Langfuse call; scoring and flushing happen in the background.
- **Flush on shutdown**: wire `shutdown()` into your framework's lifespan or `atexit`.
- **Run APM and Langfuse side by side**: they answer different questions and can share trace ids.

### 1.12 Hands-on Exercise

Add a `rewrite-query` step before retrieval that lower-cases the question and strips punctuation, traced as a `chain` observation.

1. Write `rewrite_query(question: str) -> str` in `app/pipeline.py` and decorate it with `@observe(name="rewrite-query", as_type="chain")`.
2. Call it at the start of `SupportAssistant.answer` and pass its result to `retrieve_docs`.
3. Extend `tests/test_pipeline_tracing.py::test_trace_tree_has_root_and_three_children` to expect four children.

Expected output: `pytest -q` passes, and a trace in the UI shows `rewrite-query` as the first child of `support-request` with the cleaned question as its output. The starter's `retrieve_docs` and `output_guardrail` are the pattern to copy.

[Back to top ⤴️](#-table-of-contents)

---

## 2. Stage 2: Instrumenting Code with the Python SDK

This stage covers every way the Python SDK creates observations and how to make the resulting tree match what your code does. Prerequisite: Stage 1 and a working key pair or local instance. Afterwards you can instrument synchronous, async, threaded and multi-service code, record tokens and cost for any model, attach users and sessions, and test the trace shape in pytest.

```mermaid
flowchart TD
    Q{"How is the code structured?"} -->|"a function per step"| D["@observe(as_type=...)"]
    Q -->|"a block inside a function"| C["with start_as_current_observation(...)"]
    Q -->|"start and end in different places"| M["start_observation(...) then .end()"]
    Q -->|"a framework calls the model"| I["Integration: langfuse.openai, CallbackHandler, OTel instrumentor (Stage 3)"]
    D --> T["Same OTel span, same attributes, same tree"]
    C --> T
    M --> T
    I --> T
```

### 2.1 The `@observe` Decorator

`@observe` is the least code for the most coverage. It works on sync functions, `async def` coroutines, generators and async generators.

```python
from langfuse import get_client, observe


@observe()  # name defaults to the function name, type to "span"
def load_profile(user_id: str) -> dict:
    return {"id": user_id, "plan": "pro"}


@observe(name="classify-intent", as_type="generation")
async def classify(text: str) -> str:
    get_client().update_current_generation(model="gpt-5-mini", usage_details={"input": 40, "output": 2})
    return "billing"


@observe(name="stream-answer", as_type="generation", capture_input=False)
def stream_answer(prompt: str):
    for token in ("Up", "grade ", "in ", "Settings."):
        yield token  # the span ends after the generator is exhausted; output is the joined text
```

| Option | Default | Effect |
| --- | --- | --- |
| `name` | function `__name__` | Observation name shown in the tree. |
| `as_type` | `"span"` | Any observation type except `event`. |
| `capture_input` | `True` (or `LANGFUSE_OBSERVE_DECORATOR_IO_CAPTURE_ENABLED`) | Serialise call arguments as `{"args": [...], "kwargs": {...}}`. Turn off for large or sensitive arguments. |
| `capture_output` | same | Serialise the return value. For generators, the yielded items. |
| `transform_to_string` | none | For generators: function that turns the yielded chunks into the output string. |

Inside a decorated function you change the current observation through the client: `update_current_span(...)`, `update_current_generation(...)`, `score_current_span(...)`, `score_current_trace(...)`. Everything the decorator captures goes through `mask`, so the starter's PII rules apply to arguments too (the test `test_mask_redacts_pii_before_export` proves it).

When to avoid the decorator: on functions that receive huge objects (a pandas DataFrame, a 10 MB PDF) unless you turn capture off, and on hot inner functions called thousands of times per request, where a span per call costs more than it tells you.

### 2.2 Context Managers and Manual Observations

Use a context manager when the step is a block inside a function, or when you need the observation object to set fields, read its id or score it.

```python
from langfuse import get_client

langfuse = get_client()

with langfuse.start_as_current_observation(name="checkout", as_type="span", input={"cart": 3}) as span:
    with langfuse.start_as_current_observation(name="charge-card", as_type="tool") as tool:
        tool.update(output={"status": "approved"})
    span.update(output={"order_id": "o-1"})
```

`start_observation(...)` creates an observation that is **not** made current and does **not** end by itself. Use it when the start and the end happen in different callbacks, for example a streaming response or a job that a message queue completes later.

```python
job = langfuse.start_observation(name="render-report", as_type="span", input={"report": "q3"})
# ... later, possibly from another callback
job.update(output={"pages": 12})
job.end()
```

| API | Becomes current (children nest under it) | Ends automatically | Use for |
| --- | --- | --- | --- |
| `@observe` | yes | yes, on return or raise | whole functions |
| `with start_as_current_observation(...)` | yes | yes, on block exit | blocks, when you need the object |
| `with start_as_current_observation(..., end_on_exit=False)` | yes | no, call `.end()` | streaming: keep the span open after the block returns a stream |
| `start_observation(...)` | no | no, call `.end()` | callbacks, spans that outlive the code that started them |
| `span.start_observation(...)` | no, but parented to `span` | no | explicit parent without touching the current context |
| `create_event(name=...)` | n/a | is a point in time | markers: "cache miss", "retry 2" |

An observation you never `end()` is never exported. If a manual span is missing in the UI, look for a code path that returns before `.end()`; wrap it in `try/finally`.

### 2.3 Choosing Observation Types

The type changes how the UI renders and filters an observation. Only generation-like types (`generation`, `embedding`) carry model, usage and cost.

| Type | Use it for | Example in an agent |
| --- | --- | --- |
| `span` | generic work | "build-context" |
| `generation` | a call to an LLM | "plan-next-step" |
| `embedding` | a call to an embedding model | "embed-query" |
| `agent` | a component that decides what to do next | the root "support-request" |
| `tool` | a function the model calls | "lookup-order" |
| `chain` | a fixed sequence of steps | "rewrite-then-retrieve" |
| `retriever` | fetching documents or rows | "retrieve-docs" |
| `evaluator` | code or a model that grades output | "judge-groundedness" |
| `guardrail` | a check that can block or change output | "output-guardrail" |
| `event` | a zero-duration marker | "rate-limit-hit" |

```mermaid
flowchart TD
    A["trip-planner (agent)"] --> G1["plan (generation)"]
    A --> T1["search-flights (tool)"]
    A --> R["retrieve-policies (retriever)"]
    R --> E["embed-query (embedding)"]
    A --> G2["compose-answer (generation)"]
    A --> GR["pii-check (guardrail)"]
    A --> EV["self-check (evaluator)"]
    T1 --> X["retry (event)"]
```

The rule of thumb: types describe roles, names describe steps. Filtering the whole project for `type = tool` with `level = ERROR` is how you find which tools fail most, so be consistent across services.

### 2.4 Generations: Model, Usage, Cost and Time to First Token

A generation is where money is spent, so record it precisely.

```python
from datetime import datetime, timezone

from langfuse import get_client

langfuse = get_client()

with langfuse.start_as_current_observation(
    name="answer",
    as_type="generation",
    model="gpt-5-mini",
    model_parameters={"temperature": 0.2, "max_output_tokens": 400},
    input=[{"role": "system", "content": "Be brief."}, {"role": "user", "content": "What is a trace?"}],
) as gen:
    first_token_at = datetime.now(timezone.utc)  # set when the first streamed chunk arrives
    gen.update(
        completion_start_time=first_token_at,
        output="A trace is one end-to-end operation.",
        usage_details={"input": 23, "output": 9, "cache_read_input_tokens": 0},
    )
```

| Field | Format | Why it matters |
| --- | --- | --- |
| `model` | exact provider model id | Langfuse matches it against its model definitions to infer price and tokenizer. |
| `model_parameters` | flat dict of scalars | Lets you compare runs at different temperatures in the UI. |
| `usage_details` | `{"input": int, "output": int, ...}`; any extra keys allowed | Extra keys such as `cache_read_input_tokens` or `reasoning_tokens` are kept and can be priced separately. |
| `cost_details` | `{"input": float, "output": float, "total": float}` in USD | Explicit cost wins over inferred cost. Required for private or fine-tuned models Langfuse does not know. |
| `completion_start_time` | timezone-aware `datetime` | Enables time to first token (TTFT), the latency users feel in a streaming UI. |

How cost is decided:

```mermaid
flowchart TD
    G["Generation ingested"] --> C{"cost_details sent?"}
    C -->|yes| U["Use the sent cost"]
    C -->|no| M{"model matches a model definition?"}
    M -->|no| Z["Cost stays empty"]
    M -->|yes| T{"usage_details sent?"}
    T -->|yes| P["usage x price per unit"]
    T -->|no| K["Tokenize input and output with the model's tokenizer, then price"]
```

For your own model, either add a model definition in *Project settings → Models* (a match pattern such as `(?i)^support-mini$` plus prices per usage type) or compute cost in code. The starter does the second in `app/pricing.py`:

```python
def cost_details(model: str, usage: dict[str, int]) -> dict[str, float]:
    price = PRICES.get(model)
    if price is None:
        raise KeyError(f"no price configured for model {model!r}")
    inp = usage.get("input", 0) * price.input_per_million / 1_000_000
    out = usage.get("output", 0) * price.output_per_million / 1_000_000
    return {"input": round(inp, 10), "output": round(out, 10), "total": round(inp + out, 10)}
```

| Approach | Pros | Cons |
| --- | --- | --- |
| Model definition in Langfuse | Prices change without a deploy; applies to integrations you do not control | Applies at ingestion time; past traces keep the old price |
| `cost_details` in code | Exact, testable, works offline | A price change needs a deploy; every code path must send it |
| Provider-reported cost | Matches the invoice | Only some providers report it per call |

### 2.5 Trace Attributes with `propagate_attributes`

```python
from langfuse import get_client, propagate_attributes

langfuse = get_client()

with propagate_attributes(
    user_id="u-81",
    session_id="chat-2026-11-03-u81",
    tags=["support", "beta-ui"],
    metadata={"tenant": "acme", "plan": "pro"},
    version="assistant-2.3.0",
    trace_name="support-request",
):
    with langfuse.start_as_current_observation(name="support-request", as_type="agent"):
        ...
```

| Attribute | Constraint | Use for |
| --- | --- | --- |
| `user_id` | US-ASCII, at most 200 characters | Per-user cost, quality and abuse analysis. Use an internal id, not an email. |
| `session_id` | same | Group a chat thread or a multi-step workflow; the Sessions view replays it. |
| `tags` | list of strings | Coarse filters: feature, experiment arm, customer tier. |
| `metadata` | US-ASCII keys; each value JSON-encoded to at most 200 characters | Small dimensions you filter on. Large payloads belong in observation `metadata` instead. |
| `version` | string | Version of an independently released component, such as one agent. |
| `trace_name` | string | Stable trace name even when the root observation is created by a framework. |
| `environment` | lowercase, at most 40 characters, not starting with `langfuse` | Per-request environment, for example in a shared gateway that serves dev and prod. |
| `as_baggage=True` | off by default | Also send the attributes as W3C baggage to downstream services. Baggage is sent in HTTP headers to every service you call, so never put secrets or PII in it. |

Order matters. Attributes apply to the current span and to spans created later inside the block, never to spans that already ended:

```mermaid
sequenceDiagram
    participant C as Code
    participant R as Root span
    participant A as Child A
    participant B as Child B
    C->>R: start root
    C->>A: start and end child A (no user_id yet)
    C->>C: enter propagate_attributes(user_id=u-1)
    Note over R: root gets user_id now
    C->>B: start child B (inherits user_id)
    Note over A: A never gets user_id, so cost by user undercounts
```

That is why the starter enters `propagate_attributes` before it opens the root observation.

### 2.6 Context Propagation: Threads, asyncio and Background Work

The current observation lives in a Python `contextvar`. That decides when nesting works by itself and when you must carry the context yourself.

| Concurrency model | Nests correctly by default? | What to do |
| --- | --- | --- |
| Plain function calls | yes | nothing |
| `asyncio.gather`, `create_task`, `TaskGroup` | yes, tasks copy the context when created | nothing |
| `ThreadPoolExecutor.submit` / `.map` | **no**, worker threads start with an empty context, so each call becomes its own trace | submit `contextvars.copy_context().run` |
| `threading.Thread` | **no** | run the target inside a copied context |
| Celery, RQ, Kafka consumers, cron | **no**, different process | pass `trace_id` and `parent_span_id` in the message; Stage 2.8 |

```python
import contextvars
from concurrent.futures import ThreadPoolExecutor

from langfuse import observe


@observe(name="score-chunk")
def score_chunk(chunk: str) -> int:
    return len(chunk)


@observe(name="score-document")
def score_document(chunks: list[str]) -> int:
    with ThreadPoolExecutor(max_workers=4) as pool:
        # Wrong: pool.map(score_chunk, chunks) creates one orphan trace per chunk.
        futures = [pool.submit(contextvars.copy_context().run, score_chunk, c) for c in chunks]
        return sum(f.result() for f in futures)
```

Copy the context once per task, not once for the whole loop: a single `Context` object cannot be entered by two threads at the same time, and `copy_context().run` raises `RuntimeError: cannot enter context` if you try.

### 2.7 Errors, Levels and Status Messages

Observations have a `level` (`DEBUG`, `DEFAULT`, `WARNING`, `ERROR`) and an optional `status_message`. They are the main filters for finding bad requests.

| Situation | What the SDK does by itself | What you should add |
| --- | --- | --- |
| Exception escapes an `@observe` function | Sets level `ERROR`, the exception message as `status_message`, OTel status `ERROR`, then re-raises | nothing |
| Exception escapes a `with start_as_current_observation` block | Sets OTel status `ERROR` and records the exception on the span | `update(level="ERROR", status_message=str(exc))` if you want the Langfuse level set explicitly |
| Handled failure (retry succeeded, fallback used) | nothing | `level="WARNING"` with a message: these are the requests that are slow or degraded without failing |
| Guardrail changed or blocked output | nothing | `level="WARNING"` (changed) or `"ERROR"` (blocked) |

```python
from langfuse import get_client

langfuse = get_client()

with langfuse.start_as_current_observation(name="call-model", as_type="generation", model="gpt-5-mini") as gen:
    try:
        text = "..."  # provider call
        gen.update(output=text)
    except TimeoutError as exc:
        gen.update(level="ERROR", status_message=f"provider timeout: {exc}")
        raise
```

The starter's guardrail uses the current-span form from inside a decorated function:

```python
@observe(name="output-guardrail", as_type="guardrail")
def output_guardrail(text: str) -> str:
    cleaned = redact_text(text)
    if cleaned != text:
        get_client().update_current_span(level="WARNING", status_message="redacted PII from model output")
    return cleaned
```

### 2.8 Distributed Tracing and Deterministic Trace IDs

A request that crosses a queue or a second service should still be one trace. Pass the trace id and the parent span id along and start the downstream root with `trace_context`.

```mermaid
sequenceDiagram
    autonumber
    participant API as Service A (API)
    participant Q as Queue
    participant W as Service B (worker)
    participant L as Langfuse
    API->>API: start api-gateway span
    API->>Q: message with trace_id and parent_span_id
    API->>L: export api-gateway
    Q->>W: deliver message
    W->>W: start_as_current_observation(trace_context=...)
    W->>L: export fulfilment-worker with same trace_id
    Note over L: one tree: api-gateway then fulfilment-worker
```

`examples/03_distributed_trace.py`:

```python
from langfuse import get_client

langfuse = get_client()

trace_id = langfuse.create_trace_id(seed="order-90210")

with langfuse.start_as_current_observation(
    name="api-gateway", as_type="span", trace_context={"trace_id": trace_id}
) as gateway:
    outgoing = {"trace_id": gateway.trace_id, "parent_span_id": gateway.id}

with langfuse.start_as_current_observation(
    name="fulfilment-worker", as_type="span", trace_context=outgoing
) as worker:
    worker.update(output="order packed")

print("one trace:", trace_id, langfuse.get_trace_url(trace_id=trace_id))
langfuse.flush()
```

| Line / API | Role | What happens at runtime |
| :--- | :--- | :--- |
| `create_trace_id(seed="order-90210")` | Deterministic id | Hashes the seed to 32 hex characters. The same order id always maps to the same trace, so a support tool can link to it without storing anything. Without `seed` it returns a random id. |
| `trace_context={"trace_id": ...}` | Join an existing trace | The new observation uses that trace id. Without `parent_span_id` it becomes a root inside that trace. |
| `gateway.trace_id`, `gateway.id` | Ids to forward | Put them in a message header or HTTP header. |
| `get_trace_url(trace_id=...)` | Deep link | Calls the API once to resolve the project id, then builds the UI URL. |

Between HTTP services that both run OpenTelemetry, you do not need any of this: the standard W3C `traceparent` header carries the context, and an OTel HTTP instrumentation on both sides continues the trace automatically. Use `trace_context` for queues, batch jobs and any hop that OTel propagation does not cover.

### 2.9 Scores from Code

Stage 5 covers evaluation properly. For now, three ways to attach a score from the process that created the trace:

```python
from langfuse import get_client

langfuse = get_client()

with langfuse.start_as_current_observation(name="answer", as_type="generation", model="gpt-5-mini") as gen:
    gen.update(output="...")
    gen.score(name="format-ok", value=1, data_type="BOOLEAN")  # on this observation
    gen.score_trace(name="answer-type", value="answered", data_type="CATEGORICAL")  # on the trace
    trace_id = gen.trace_id

# Later, anywhere, with only the id: e.g. a thumbs-down that arrives an hour later
langfuse.create_score(name="user-feedback", value=0, data_type="BOOLEAN", trace_id=trace_id, comment="wrong plan")
```

The starter routes all scores through a small `ScoreSink` protocol (`app/observability.py`) so that tests can collect them in memory and production sends them with `create_score`. Scores are batched and sent by a background thread, like spans.

### 2.10 Testing Instrumentation with an In-Memory Exporter

Instrumentation is code, and it regresses like code: a refactor moves a call out of a `with` block and the generation is suddenly a root. Test the trace shape. The SDK accepts any OpenTelemetry `SpanExporter`, so tests can capture spans without a server. From `tests/conftest.py`:

```python
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.observability import build_langfuse

_EXPORTER = InMemorySpanExporter()
_LANGFUSE = build_langfuse(TEST_SETTINGS, span_exporter=_EXPORTER, tracer_provider=TracerProvider(), flush_at=1)


@pytest.fixture
def spans(langfuse):
    _EXPORTER.clear()

    def collect():
        langfuse.flush()
        return {span.name: span for span in _EXPORTER.get_finished_spans()}

    yield collect
    _EXPORTER.clear()
```

And one of the tests in `tests/test_pipeline_tracing.py`:

```python
def test_trace_attributes_propagate_to_every_observation(langfuse, spans):
    make_assistant(langfuse).answer("How do I share a notebook?", user_id="u-42", session_id="chat-7")
    for span in spans().values():
        assert span.attributes["user.id"] == "u-42"
        assert span.attributes["session.id"] == "chat-7"
        assert span.attributes["langfuse.trace.tags"] == ("support",)
```

| Line / API | Role | What happens at runtime |
| :--- | :--- | :--- |
| `InMemorySpanExporter()` | Capture target | Stores finished spans in a list instead of sending them. |
| `tracer_provider=TracerProvider()` | Private provider | Keeps the test spans away from any global OTel provider another library registered. |
| module-level `_LANGFUSE` | Exactly one client | The SDK is a singleton per public key and `@observe` looks it up with `get_client()`. A second client with another key would make `@observe` skip tracing. |
| `langfuse.flush()` in `collect` | Drain the batch processor | Without it the last spans may still be queued. |
| `span.attributes["user.id"]` | Assert on the wire format | Langfuse maps OTel attributes: `user.id`, `session.id`, `langfuse.observation.type`, `langfuse.observation.usage_details` (JSON string), `langfuse.observation.metadata.<key>`. |

What to assert: names, parent-child links, observation types, that trace attributes reach every span, that generations carry model, usage and cost, and that masking removed PII. Do not assert on timings or on exact JSON formatting of inputs.

### 2.11 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| `ThreadPoolExecutor.map` over a decorated function | One trace per item in the UI, each with a single observation, instead of children under the parent | Submit `contextvars.copy_context().run` per task (2.6). |
| One copied `Context` reused across threads | `RuntimeError: cannot enter context: <Context ...> is already entered` | Call `copy_context()` per submitted task. |
| `propagate_attributes` entered after child spans ended | User or session filter misses some observations; cost per user is lower than the bill | Enter it before the root observation. |
| Email or name as `user_id` | PII in every span; `user_id` longer than 200 characters dropped | Use an internal, opaque id. |
| `start_observation` without `end()` on an early return | Observation never appears | `try/finally: span.end()`, or use a context manager. |
| Large objects captured by `@observe` | Slow requests, huge traces, export batches rejected as too large | `capture_input=False` / `capture_output=False`, and record a summary with `update(...)`. |
| Model name with a provider prefix or deployment name | Cost is empty for generations that should be priced | Send the canonical model id, or add a model definition whose match pattern covers your name. |
| Naive `datetime` for `completion_start_time` | TTFT negative or hours off | Use `datetime.now(timezone.utc)`. |
| Asserting on spans without `flush()` in tests | Flaky tests that pass locally and fail in CI | Flush before reading the exporter. |

### 2.12 Best Practices

- **Decorate functions, use context managers for blocks**: the decorator is shorter and cannot forget to end a span.
- **Set trace attributes first**: `propagate_attributes` around the root so every observation is counted.
- **Pick observation types deliberately**: consistent `tool`, `retriever` and `guardrail` types make cross-service filters work.
- **Always send `usage_details` for generations**: cost and token dashboards are only as complete as usage data.
- **Record degraded paths as `WARNING`**: retries and fallbacks are where latency and quality problems hide.
- **Use deterministic trace ids for business objects**: `create_trace_id(seed=order_id)` links tickets and traces without a lookup table.
- **Test the trace tree**: an in-memory exporter makes instrumentation regressions fail CI.

### 2.13 Hands-on Exercise

Make the starter's retrieval parallel and keep the tree intact.

1. Split `data/kb.json` into two shards in memory and search both in `retrieve_docs` with a `ThreadPoolExecutor`, one `@observe(name="search-shard", as_type="retriever")` call per shard.
2. Write the naive version first with `pool.map`, run `pytest -q`, and watch `test_trace_tree_has_root_and_three_children` fail because the shard spans are not children of the root.
3. Fix it with `contextvars.copy_context().run` per task.

Expected output: the test passes with `search-shard` spans nested under `retrieve-docs`, all sharing the root's `trace_id`. The pattern is in section 2.6; the assertions to extend are in `tests/test_pipeline_tracing.py`.

[Back to top ⤴️](#-table-of-contents)

---

## 3. Stage 3: Integrations, OpenTelemetry and Data Hygiene

Most LLM calls in real code go through a provider SDK or a framework, not through spans you write by hand. This stage covers the integrations that trace them for you, how Langfuse decides which OpenTelemetry spans to keep, how to send OTLP from any language, and how to keep PII and noise out of your traces. Prerequisite: Stage 2. Afterwards you can trace an OpenAI, LangChain or OTel-instrumented app with a few lines, mask data at both SDK and export level, and control volume with sampling and environments.

```mermaid
flowchart LR
    subgraph Sources["Span sources in one process"]
        A["Your @observe and context managers"]
        B["langfuse.openai drop-in"]
        C["langfuse.langchain CallbackHandler"]
        D["Third-party OTel instrumentors: OpenInference, OpenLLMetry, Pydantic AI, LiteLLM"]
        E["Generic OTel: HTTP server, DB client"]
    end
    A --> F{"should_export_span"}
    B --> F
    C --> F
    D --> F
    E --> F
    F -->|"default: Langfuse, gen_ai.*, known LLM scopes"| M["mask_otel_spans"]
    F -->|"dropped by default"| X["not sent to Langfuse"]
    M --> O["OTLP exporter to Langfuse"]
```

### 3.1 The OpenAI Drop-in

Change one import and every OpenAI call becomes a generation with model, parameters, messages, output, token usage and cost.

```python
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
```

| Line / API | Role | What happens at runtime |
| :--- | :--- | :--- |
| `from langfuse.openai import openai` | Patched module | Re-exports the real `openai` package with its client methods wrapped. Your code keeps the normal OpenAI API. |
| `name=`, `metadata=` | Extra kwargs | Consumed by the wrapper and not sent to OpenAI. `langfuse_prompt=` links a Langfuse prompt (Stage 4). |
| call inside `@observe` or a `with` block | Nesting | The generation becomes a child of the current observation; outside any span it is its own trace. |
| streaming (`stream=True`) | Streaming support | The wrapper accumulates chunks and closes the generation when the stream is consumed. Ask the API to include usage in the stream so token counts are exact. |

The wrapper also covers async clients, Azure OpenAI and the Responses API. It is the right default when OpenAI (or an OpenAI-compatible endpoint such as a vLLM or Ollama server) is your provider.

### 3.2 LangChain and LangGraph

LangChain has its own callback system. Langfuse plugs into it with a handler you pass in the run config.

```python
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
```

Each runnable becomes an observation: the chain a span, the chat model a generation with usage, tools and retrievers their own types. LangGraph uses the same handler: pass it in the `config` of `graph.invoke(...)` or `graph.stream(...)`, and every node becomes a child of the graph run.

| Integration style | Code change | Coverage | Choose when |
| --- | --- | --- | --- |
| Drop-in module (`langfuse.openai`) | one import | provider calls only | you call a provider SDK directly |
| Callback handler (`CallbackHandler`) | pass a handler per call or per graph | every runnable in the framework | LangChain, LangGraph |
| OTel instrumentor (third-party) | `Instrumentor().instrument()` at startup | whatever the instrumentor covers | frameworks that emit OTel natively (Pydantic AI, LlamaIndex via OpenInference, LiteLLM, Vercel AI SDK) |
| Manual spans | write them | exactly what you choose | your own steps between framework calls |

These compose. A typical agent has `@observe` on your own functions, the OpenAI drop-in for direct calls and a callback handler for the LangGraph part, all in one tree because they share the OTel context.

### 3.3 Third-Party OpenTelemetry Instrumentation and Export Filters

The SDK registers a span processor on an OpenTelemetry `TracerProvider`. If your app also uses OTel for HTTP, database or queue spans, Langfuse would see those too, so it filters. The default `should_export_span` keeps a span when any of these is true:

- it was created by the Langfuse SDK tracer (`is_langfuse_span`);
- it has any `gen_ai.*` semantic-convention attribute (`is_genai_span`);
- its instrumentation scope is a known LLM instrumentor such as `openinference`, `litellm`, `pydantic-ai`, `ai` (Vercel AI SDK), `vllm` or `opentelemetry.instrumentation.openai` (`is_known_llm_instrumentor`).

Everything else (FastAPI, `requests`, SQLAlchemy spans) stays in your APM pipeline and is not sent to Langfuse. To widen or narrow the filter, pass your own predicate and reuse the helpers:

```python
from langfuse import Langfuse
from langfuse.span_filter import is_default_export_span


def export_to_langfuse(span) -> bool:
    if span.instrumentation_scope and span.instrumentation_scope.name == "app.vector_store":
        return True  # our own vector-store spans are useful context in Langfuse
    if span.name.startswith("healthcheck"):
        return False
    return is_default_export_span(span)


langfuse = Langfuse(should_export_span=export_to_langfuse)
```

Two pitfalls with shared providers. First, if a global `TracerProvider` already exists when Langfuse starts, Langfuse adds its processor to it, so sampling configured on that provider also applies to Langfuse spans. Second, if you pass a separate `tracer_provider=` to isolate Langfuse, the active-span context is still shared between providers, which can produce trees that mix spans Langfuse never receives. Isolate only when you must, and test the tree.

### 3.4 Sending OTLP Directly from Any Language

Langfuse is an OpenTelemetry backend. Any OTLP/HTTP exporter can send to it:

| Setting | Value |
| --- | --- |
| Endpoint (traces) | `<base_url>/api/public/otel/v1/traces` (base for exporters that append the path: `<base_url>/api/public/otel`) |
| Protocol | OTLP over HTTP, protobuf or JSON. gRPC is not supported. |
| Auth header | `Authorization: Basic base64(public_key:secret_key)` |
| Optional header | `x-langfuse-ingestion-version: 4` opts into the newer real-time ingestion path where it is available (Langfuse Cloud Fast Preview, v4-capable servers) |

An OpenTelemetry Collector can fan out the same spans to your APM and to Langfuse:

```yaml
# otel-collector.yaml
receivers:
  otlp:
    protocols:
      grpc:
      http:

processors:
  batch:
  filter/llm-only:
    error_mode: ignore
    traces:
      span:
        - 'attributes["gen_ai.request.model"] == nil and attributes["langfuse.observation.type"] == nil'

exporters:
  otlphttp/langfuse:
    endpoint: https://cloud.langfuse.com/api/public/otel
    headers:
      Authorization: "Basic ${env:LANGFUSE_AUTH}"   # base64 of pk-lf-...:sk-lf-...
  otlphttp/apm:
    endpoint: https://apm.internal.example:4318

service:
  pipelines:
    traces/apm:
      receivers: [otlp]
      processors: [batch]
      exporters: [otlphttp/apm]
    traces/langfuse:
      receivers: [otlp]
      processors: [filter/llm-only, batch]
      exporters: [otlphttp/langfuse]
```

A Go service with no Langfuse SDK at all, exporting a generation with GenAI semantic-convention attributes:

```go
package main

import (
	"context"
	"encoding/base64"
	"log"
	"os"

	"go.opentelemetry.io/otel/attribute"
	"go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracehttp"
	sdktrace "go.opentelemetry.io/otel/sdk/trace"
)

func main() {
	ctx := context.Background()
	auth := base64.StdEncoding.EncodeToString([]byte(os.Getenv("LANGFUSE_PUBLIC_KEY") + ":" + os.Getenv("LANGFUSE_SECRET_KEY")))
	exp, err := otlptracehttp.New(ctx,
		otlptracehttp.WithEndpointURL(os.Getenv("LANGFUSE_BASE_URL")+"/api/public/otel/v1/traces"),
		otlptracehttp.WithHeaders(map[string]string{"Authorization": "Basic " + auth}),
	)
	if err != nil {
		log.Fatal(err)
	}
	tp := sdktrace.NewTracerProvider(sdktrace.WithBatcher(exp))
	defer func() { _ = tp.Shutdown(ctx) }() // flushes on exit

	_, span := tp.Tracer("billing-service").Start(ctx, "summarise-invoice")
	span.SetAttributes(
		attribute.String("gen_ai.request.model", "gpt-5-mini"),
		attribute.Int("gen_ai.usage.input_tokens", 812),
		attribute.Int("gen_ai.usage.output_tokens", 64),
		attribute.String("user.id", "u-81"),
		attribute.String("session.id", "billing-chat-9"),
	)
	span.End()
}
```

Langfuse maps `gen_ai.*` attributes to generation fields (model, usage) and recognises `user.id`, `session.id` and the `langfuse.*` attributes the Python SDK writes (Stage 2.10). Use the SDK where one exists for your language; use raw OTLP for languages without one or when a collector already sits in the path.

### 3.5 Masking PII: `mask` and `mask_otel_spans`

There are two masking hooks, and they run at different points.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant SDK as Langfuse SDK
    participant Ext as Third-party instrumentor
    participant P as Span processor
    participant X as Exporter
    Code->>SDK: update(input=..., output=...)
    SDK->>SDK: mask(data=...) on each value
    SDK->>P: span ends with masked attributes
    Ext->>P: span ends with raw gen_ai.* attributes
    P->>P: should_export_span filter
    P->>X: batch
    X->>X: mask_otel_spans(params) can patch any attribute
    X->>X: send
```

| Hook | Runs on | Sees | Use for |
| --- | --- | --- | --- |
| `mask(data=..., **kwargs)` | every input, output and metadata value set through the Langfuse SDK, including `@observe` captures and the OpenAI and LangChain integrations | one Python value at a time | your own PII rules: emails, card numbers, ids |
| `mask_otel_spans(params=...)` | each export batch, after filtering | final OTel attributes of every span, including third-party ones | scrubbing attributes that OpenInference, LiteLLM or other instrumentors wrote |

The starter's `mask` from `app/masking.py`:

```python
_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[EMAIL]"),
    (re.compile(r"\b\d(?:[ -]?\d){12,15}\b"), "[CARD]"),
    (re.compile(r"\b(?:sk|pk)-[A-Za-z0-9-]{8,}\b"), "[SECRET]"),
    (re.compile(r"\+?\d{1,3}[ .-]?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}\b"), "[PHONE]"),
]


def mask(*, data: Any, **_: Any) -> Any:
    try:
        if isinstance(data, str):
            return redact_text(data)
        if isinstance(data, dict):
            return {key: mask(data=value) for key, value in data.items()}
        if isinstance(data, (list, tuple)):
            return [mask(data=value) for value in data]
        return data
    except Exception:
        return "[MASKING_FAILED]"
```

| Line / API | Role | What happens at runtime |
| :--- | :--- | :--- |
| keyword-only `data` | SDK contract | The SDK calls `mask(data=value)`; accept `**kwargs` for forward compatibility. |
| recursion into dict, list, tuple | Structured inputs | Chat messages are lists of dicts, so masking only top-level strings would miss them. |
| `except Exception` returning a constant | Fail closed | A bug in a regex must not crash the request, and must not export the raw value either. |

An export-stage hook for attributes written by another library:

```python
import json
from typing import Optional

from langfuse import Langfuse
from langfuse.types import MaskOtelSpansParams, MaskOtelSpansResult, OtelSpanPatch

from app.masking import redact_text


def mask_otel_spans(*, params: MaskOtelSpansParams) -> Optional[MaskOtelSpansResult]:
    patches = {}
    for identifier, span in params.spans.items():
        changed = {}
        for key, value in span.attributes.items():
            if key.startswith(("gen_ai.prompt", "gen_ai.completion", "input.value", "output.value")) and isinstance(value, str):
                cleaned = redact_text(value)
                if cleaned != value:
                    changed[key] = cleaned
            elif key.startswith("langfuse.observation.metadata.") and isinstance(value, str):
                try:
                    decoded = json.loads(value)  # SDK metadata values are JSON-encoded strings
                except json.JSONDecodeError:
                    continue
                if isinstance(decoded, str) and redact_text(decoded) != decoded:
                    changed[key] = json.dumps(redact_text(decoded))
        if changed:
            patches[identifier] = OtelSpanPatch(set_attributes=changed)
    return MaskOtelSpansResult(span_patches=patches)


langfuse = Langfuse(mask_otel_spans=mask_otel_spans)
```

Keep it fast and deterministic: it runs on the exporter thread (and on the caller thread during `flush()`), and if it raises, the SDK drops the whole batch rather than risk exporting unmasked data. Regex masking is a safety net, not a privacy guarantee; for regulated data, do not send the content at all (`capture_input=False`) and log a hash or a length instead.

### 3.6 Sampling, Environments and Releases

```python
from langfuse import Langfuse

langfuse = Langfuse(
    environment="production",   # or LANGFUSE_TRACING_ENVIRONMENT
    release="2026.11.03-4f2a9c1",  # or LANGFUSE_RELEASE; CI variables are picked up automatically
    sample_rate=0.25,           # or LANGFUSE_SAMPLE_RATE
)
```

| Control | Granularity | Effect on data | Use when |
| --- | --- | --- | --- |
| `environment` | per client or per request (`propagate_attributes(environment=...)`) | Every observation is labelled; the UI filters by it | always; one project can hold dev, staging and prod without mixing dashboards |
| `release` | per client | Group and compare metrics across deploys | always; it answers "did yesterday's deploy change cost or quality?" |
| `sample_rate` | per client, decided per trace at the root | Unsampled traces are not exported at all | very high volume where 100% costs more than it tells |
| `tracing_enabled=False` | per client | Nothing exported, code paths unchanged | tests, local runs without keys |
| `should_export_span` | per span | Drops individual spans | removing noisy third-party spans |

Sampling is head-based: the decision is made when the root starts, so a trace is either complete or absent. It is random, so it cannot keep "all errors and 10% of the rest". If you need that, keep `sample_rate=1.0` in the SDK and drop traces later in an OpenTelemetry Collector with tail sampling. Two verified details matter in practice. An unsampled trace still has an id (`get_current_trace_id()` returns it) while its spans do not record, so scores created for it point at a trace that does not exist; check `opentelemetry.trace.get_current_span().is_recording()` first, as `app/pipeline.py` does. And `sample_rate` configures the sampler of the `TracerProvider` Langfuse creates itself; if you pass `tracer_provider=` or another library registered a global provider first, configure a `TraceIdRatioBased` sampler on that provider instead.

### 3.7 Multi-modal Inputs and Media

Images, audio and PDFs in inputs or outputs are uploaded as separate media objects instead of being inlined as base64 in the span, which would make spans huge.

```python
from langfuse import LangfuseMedia, get_client

langfuse = get_client()

with open("receipt.png", "rb") as f:
    image = LangfuseMedia(content_bytes=f.read(), content_type="image/png")

with langfuse.start_as_current_observation(name="read-receipt", as_type="generation", model="gpt-5-mini") as gen:
    gen.update(input={"instruction": "Extract the total", "image": image}, output={"total": "42.10 EUR"})
```

| Approach | Span size | UI | When |
| --- | --- | --- | --- |
| `LangfuseMedia(...)` | small reference | Rendered inline (images, audio, PDF) | you control the input object |
| base64 data URI in OpenAI-style messages | small, the SDK extracts and uploads it | Rendered inline | provider SDK messages |
| URL to your own storage | small | Link only | files already in your bucket, or data you must not copy |
| Raw base64 in metadata | large, may exceed batch limits | Unreadable text | never |

`LANGFUSE_MEDIA_UPLOAD_ENABLED=false` disables uploads, for example when policy forbids copying user files to the observability store.

### 3.8 The TypeScript SDK in Brief

For Node.js services the current TypeScript SDK follows the same model: it is OpenTelemetry-based and split into packages for tracing, the OTel span processor and the API client.

```bash
npm install @langfuse/tracing @langfuse/otel @opentelemetry/sdk-node
```

```typescript
import { NodeSDK } from "@opentelemetry/sdk-node";
import { LangfuseSpanProcessor } from "@langfuse/otel";
import { startActiveObservation } from "@langfuse/tracing";

const sdk = new NodeSDK({ spanProcessors: [new LangfuseSpanProcessor()] }); // reads LANGFUSE_* env vars
sdk.start();

await startActiveObservation("support-request", async (root) => {
  root.update({ input: { question: "How do refunds work?" } });
  await startActiveObservation(
    "generate-answer",
    async (gen) => {
      gen.update({ model: "gpt-5-mini", output: "Annual plans: 14 days.", usageDetails: { input: 40, output: 8 } });
    },
    { asType: "generation" },
  );
  root.update({ output: { answer: "Annual plans: 14 days." } });
});

await sdk.shutdown(); // flush before exit
```

| Concept | Python | TypeScript |
| --- | --- | --- |
| Open a current observation | `with langfuse.start_as_current_observation(name=..., as_type=...)` | `await startActiveObservation(name, fn, { asType })` |
| Decorate / wrap a function | `@observe(...)` | `observe(fn, { name, asType })` |
| Export pipeline | built into `Langfuse(...)` | `LangfuseSpanProcessor` added to your OTel SDK |
| Flush | `langfuse.flush()` / `shutdown()` | `await sdk.shutdown()` or `forceFlush()` on the processor |
| Field names | `snake_case` (`usage_details`) | `camelCase` (`usageDetails`) |

### 3.9 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Importing `openai` before `langfuse.openai` and using that client | No generations appear for OpenAI calls | Create the client from the module imported from `langfuse.openai`. |
| Streaming without usage in the stream | Generations show output but zero tokens and cost | Request usage in the final chunk (`stream_options={"include_usage": True}` for Chat Completions). |
| Expecting FastAPI or DB spans in Langfuse | They are missing although your APM shows them | Default export filter drops non-LLM spans; widen `should_export_span` if you want them. |
| OTLP exporter configured for gRPC | Connection errors or `404` from Langfuse | Use OTLP/HTTP (`http/protobuf`) on port 443 of the base URL. |
| `Authorization` header with `pk:sk` not base64-encoded | `401 Unauthorized` | Base64-encode `public_key:secret_key`. |
| `mask` that raises on unexpected types | Requests fail, or exported data lost | Catch everything and return a placeholder, as the starter does. |
| `mask_otel_spans` doing network or slow work | Export falls behind, memory grows, batches dropped | Keep it CPU-only and fast; precompile regexes. |
| Sampling below 1.0 while scoring every request | Scores reference traces that were never stored | Score only when the current span `is_recording()`. |
| `sample_rate=0.1` with your own `tracer_provider=` | Every trace still exported; the bill does not drop | The SDK only sets the sampler on a provider it creates. Configure the sampler on your provider. |
| Base64 images in metadata | Huge spans, batch rejected for size | Use `LangfuseMedia` or URLs. |

### 3.10 Best Practices

- **Prefer integrations over hand-written generation spans**: they record usage, parameters and streaming correctly and stay current with provider SDKs.
- **Keep the default export filter unless you have a reason**: Langfuse is for LLM context, your APM is for HTTP and database spans.
- **Mask at the SDK level first, at export level second**: `mask` handles your data, `mask_otel_spans` handles what libraries write.
- **Fail closed in masking code**: a placeholder is better than a crash or a leak.
- **Always set environment and release**: they cost nothing and make every dashboard comparable across deploys.
- **Sample only when volume forces it**: complete data is what makes rare failures findable.
- **Use a Collector for fan-out in polyglot systems**: one OTLP stream from every service, routed to APM and Langfuse.

### 3.11 Hands-on Exercise

Add a phone-number leak test and an export-stage mask to the starter.

1. Add a knowledge-base article to `data/kb.json` whose text contains a phone number, for example "Call +1 415-555-0100 for billing help".
2. Write a test that asks a billing question, then asserts that the `output-guardrail` span has `langfuse.observation.level == "WARNING"` and that no exported attribute on any span contains `415-555-0100`.
3. Add a `mask_otel_spans` function to `app/observability.py` (pattern in 3.5), pass it to `Langfuse(...)` in `build_langfuse`, and add a test that a span with a raw `gen_ai.prompt.0.content` attribute is patched before export.

Expected output: `pytest -q` passes; the guardrail span is a `WARNING`, the answer contains `[PHONE]`, and the export-stage mask test proves third-party attributes are scrubbed. The existing masking tests in `tests/test_units.py` and `tests/test_pipeline_tracing.py::test_mask_redacts_pii_before_export` show the assertion style.

[Back to top ⤴️](#-table-of-contents)

---

## 4. Stage 4: Prompt Management

Prompts change more often than code and are often edited by people who do not deploy code. Langfuse stores them as named, versioned templates with labels, serves them to the SDK with a client-side cache, and links each generation to the version that produced it. Prerequisite: Stages 1-3. Afterwards you can move a hard-coded prompt into Langfuse, promote and roll back versions with labels, and survive a Langfuse outage without failing requests.

```mermaid
flowchart LR
    E["Editor or CI creates version N"] --> L{"Labels"}
    L -->|"staging"| S["Staging app: get_prompt(label='staging')"]
    L -->|"production"| P["Production app: get_prompt() defaults to production"]
    P --> G["Generation linked to name + version"]
    G --> M["Metrics per prompt version: latency, cost, scores"]
    M -->|"regression"| R["Move the production label back to N-1"]
```

### 4.1 Text and Chat Prompts, Versions and Labels

A prompt has a name, a type (`text` or `chat`), immutable versions numbered from 1, and labels that point at versions. `production` is what `get_prompt` returns by default; `latest` always points at the newest version and is managed by Langfuse. A label can point at only one version at a time, which is what makes promotion and rollback a single operation.

```python
from langfuse import get_client

langfuse = get_client()

langfuse.create_prompt(
    name="support-answer",
    type="text",
    prompt=(
        "You are a support assistant for {{product}}.\n"
        "Answer only from the context. Cite sources as [doc-id].\n"
        "Context:\n{{context}}\n\nQuestion: {{question}}"
    ),
    labels=["staging"],
    config={"model": "gpt-5-mini", "temperature": 0},
    commit_message="cite sources with doc ids",
)

langfuse.create_prompt(
    name="support-chat",
    type="chat",
    prompt=[
        {"role": "system", "content": "You support {{product}} users. Be brief."},
        {"type": "placeholder", "name": "history"},
        {"role": "user", "content": "{{question}}"},
    ],
    labels=["production"],
)
```

| Field | Purpose |
| --- | --- |
| `{{variable}}` | Filled by `compile(**values)`. Unknown variables are left as-is, which is how the starter's `compile_template` behaves too. |
| `{"type": "placeholder", "name": ...}` | Chat prompts only: a slot where `compile(history=[...])` inserts a list of messages, such as conversation history. |
| `config` | Free-form JSON stored with the version: model, temperature, tool schemas, response format. Read it with `prompt.config` so a prompt change can also change parameters. |
| `labels` | Deployment targets: `production`, `staging`, a tenant name, an experiment arm. |
| `commit_message` | Why this version exists; shown in the version history. |

### 4.2 Fetching, Caching and Fallbacks

```python
prompt = langfuse.get_prompt(
    "support-answer",
    label="production",          # default; or version=7 to pin
    cache_ttl_seconds=300,       # default 60, or LANGFUSE_PROMPT_CACHE_DEFAULT_TTL_SECONDS
    fallback="Answer the question: {{question}}",
)
text = prompt.compile(product="Quillpad", context="...", question="How do refunds work?")
```

```mermaid
sequenceDiagram
    participant App
    participant Cache as SDK prompt cache
    participant API as Langfuse API
    App->>Cache: get_prompt(support-answer)
    alt fresh entry
        Cache-->>App: cached version, no network
    else expired entry
        Cache-->>App: stale version immediately
        Cache->>API: refresh in background
        API-->>Cache: new version
    else no entry (cold start)
        Cache->>API: fetch with retries
        alt API reachable
            API-->>Cache: version N
            Cache-->>App: version N
        else API down
            Cache-->>App: fallback, is_fallback = True
        end
    end
```

The cache makes prompt management safe for latency: after the first fetch, `get_prompt` is a dictionary lookup, and an expired entry is served while the refresh happens in the background. The only blocking fetch is the very first one per process, which is why the fallback matters. The starter's `app/prompts.py` always passes one:

```python
def resolve_prompt(name: str, langfuse: Any | None = None, label: str = "production", **values: Any) -> ResolvedPrompt:
    if langfuse is not None:
        prompt = langfuse.get_prompt(name, label=label, fallback=FALLBACKS[name], cache_ttl_seconds=300)
        return ResolvedPrompt(
            name=name,
            text=prompt.compile(**values),
            version=None if prompt.is_fallback else prompt.version,
            is_fallback=prompt.is_fallback,
            client=None if prompt.is_fallback else prompt,
        )
    return ResolvedPrompt(name=name, text=compile_template(FALLBACKS[name], **values), version=None, is_fallback=True)
```

To remove even the first-request fetch, warm the cache at startup by calling `get_prompt` for each prompt the service uses before it accepts traffic.

### 4.3 Linking Prompts to Generations

A link from generation to prompt version is what turns prompt management into an analysis tool: the prompt page then shows latency, token usage, cost and scores per version.

| Where the generation is created | How to link |
| --- | --- |
| Your own `start_as_current_observation(as_type="generation")` | `prompt=prompt` argument (the starter's `prompt=prompt.client`) |
| `update_current_generation(...)` inside `@observe` | `prompt=prompt` |
| `langfuse.openai` drop-in | `langfuse_prompt=prompt` kwarg on the create call |
| LangChain | `prompt.get_langchain_prompt()` to build the template, and set the prompt in the template's metadata so the handler links it |
| Third-party OTel instrumentation | `propagate_attributes(prompt=prompt)` around the call |

Never link a fallback. It has no version in Langfuse, so the link would be wrong; the SDK refuses to link fallbacks through `propagate_attributes`, and the starter passes `None` when `is_fallback` is true.

### 4.4 Promotion, Rollback and Change Control

Labels make a release process out of prompt edits:

1. Create version N with label `staging`.
2. Run the dataset experiment (Stage 5) against `label="staging"`.
3. If scores hold, move `production` to N. Rollback is moving it back.

```python
# promote version 8 to production (labels are unique, so version 7 loses it)
langfuse.update_prompt(name="support-answer", version=8, new_labels=["production"])
```

`update_prompt` invalidates the local SDK cache for that prompt name in the calling process; other processes pick up the change when their cache entry expires, so a rollback reaches the whole fleet within one TTL. Choose the TTL with that in mind: 60 to 300 seconds is a reasonable range for most services.

| Approach | Change without deploy | Review | Rollback time | Best for |
| --- | --- | --- | --- | --- |
| Prompts in code | no | code review | one deploy | small teams, prompts tightly coupled to code |
| Langfuse prompts, label per environment | yes | version history, protected labels where available | one TTL | product teams iterating on wording |
| Langfuse prompts managed from CI (create via SDK in a pipeline) | yes, gated | pull request plus experiment | one TTL | regulated or high-traffic features |

### 4.5 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| No fallback | First request after a cold start fails with a network error when Langfuse is unreachable | Always pass `fallback=`; warm the cache at startup. |
| `cache_ttl_seconds=0` in production | A network call on every request, latency spikes | Use a TTL; set 0 only in development. |
| Fetching a chat prompt without `type="chat"` while passing a chat fallback | Type mismatch errors or a text prompt where messages were expected | Pass `type="chat"` for chat prompts. |
| Linking the fallback | Generations attributed to a version that did not run | Link only when `is_fallback` is false. |
| Variable name typo | Literal `{{questoin}}` reaches the model | Test with `prompt.variables`, or assert no `{{` remains after `compile`. |
| Putting secrets in `config` | Anyone with project access reads them | Keep secrets in your secret store; `config` is for parameters. |

### 4.6 Best Practices

- **Always ship a fallback in code**: prompt management must never be a single point of failure.
- **Pin by label, not by version, in services**: labels give you rollback without a deploy.
- **Store model parameters in `config`**: a prompt and the settings it was tuned for change together.
- **Link every generation to its prompt**: per-version metrics are the payoff of the whole feature.
- **Gate `production` promotions on an experiment**: Stage 5 shows how.

### 4.7 Hands-on Exercise

Move the starter's `support-answer` prompt into your Langfuse project and promote a second version.

1. Create `support-answer` with the text from `app/prompts.py` and the label `production` (use the snippet in 4.1).
2. Start the service with keys set; confirm in the UI that `generate-answer` now links to `support-answer` version 1 and that `metadata.prompt_fallback` is `false`.
3. Create version 2 that asks for one-sentence answers, label it `production`, wait one TTL (300 s in the starter) and send another request.

Expected output: generations before the change link to version 1 and after it to version 2, and the prompt's metrics tab shows both. Stop Langfuse (or set a wrong base URL) and restart the service: answers still work and `prompt_fallback` becomes `true`.

[Back to top ⤴️](#-table-of-contents)

---

## 5. Stage 5: Scores, Evaluation, Datasets and Experiments

Tracing tells you what happened; evaluation tells you whether it was good. Langfuse stores every quality signal as a score and adds two workflows on top: online evaluation of production traces and offline experiments on datasets. Prerequisite: Stages 1-4. Afterwards you can collect user feedback, run managed LLM-as-a-judge evaluators, build a dataset from production traces and compare two prompt versions item by item.

```mermaid
flowchart TD
    subgraph Online["Online: production traffic"]
        T["Traces"] --> U["User feedback scores"]
        T --> C["Code scores from the app"]
        T --> J["LLM-as-a-judge evaluators in Langfuse"]
        T --> H["Annotation queues: human review"]
    end
    subgraph Offline["Offline: before release"]
        D["Dataset items"] --> X["run_experiment: task over every item"]
        X --> E["Item and run evaluators"]
        E --> R["Run comparison and CI gate"]
    end
    H -->|"bad traces become test cases"| D
```

### 5.1 Scores: the Common Currency

| Data type | Value | Typical source | Aggregation in dashboards |
| --- | --- | --- | --- |
| `NUMERIC` | float | groundedness 0..1, latency budget ratio, judge rating 1-5 | mean, percentiles, distribution |
| `BOOLEAN` | `1` or `0` | thumbs up or down, "cites sources", "valid JSON" | share of true |
| `CATEGORICAL` | string | "answered" or "handoff", error class, sentiment | counts per category |
| `TEXT`, `CORRECTION` | free text | annotator notes, corrected output | review, not aggregation |

A **score config** (Project settings → Scores) fixes the name, type, range or categories of a score. Pass its id as `config_id` and Langfuse rejects values that do not fit, which keeps dashboards clean when several teams emit the same score.

The starter's three code scores and the user-feedback score follow these rules: `groundedness` is NUMERIC and targets the generation, `cites-sources` and `user-feedback` are BOOLEAN, `answer-type` is CATEGORICAL. They are created through `create_score` after the trace finished, which is the same call a nightly job or a webhook handler would make days later.

### 5.2 Online Evaluation: LLM-as-a-Judge in Langfuse

Managed evaluators run inside Langfuse, not in your service. You pick an evaluator template (hallucination, relevance, toxicity, or your own prompt), a judge model connection, a filter for which observations or traces to evaluate, a sampling rate and a mapping from trace fields to the template's variables. Langfuse runs the judge asynchronously and writes a score with the judge's reasoning as the comment.

| Approach | Latency impact | Cost control | Best for |
| --- | --- | --- | --- |
| Code scores in the app | microseconds | free | deterministic checks: format, citations, length, regex |
| Managed LLM-as-a-judge | none (async) | sampling rate and filters | semantic quality: faithfulness, helpfulness, tone |
| External evaluation job reading the API | none | you decide | custom judges, Ragas or DeepEval metrics, batch scoring |
| Human annotation queues | none | reviewer time | ground truth, judge calibration |

Judges are models and they drift and disagree. Calibrate one before trusting it: label 50-100 traces by hand in an annotation queue, run the judge on the same traces, and compare. If agreement is poor, fix the judge prompt before it gates anything.

### 5.3 Datasets and Experiments

A dataset is a list of items with `input`, optional `expected_output` and `metadata`. An experiment runs your application over every item, traces each run and scores it.

```python
from langfuse import Evaluation, get_client

langfuse = get_client()

langfuse.create_dataset(name="support-golden")
langfuse.create_dataset_item(
    dataset_name="support-golden",
    input={"question": "How do refunds work?"},
    expected_output={"source": "billing-02"},
)


def task(*, item, **kwargs):
    # call the real application code; the starter's SupportAssistant fits here
    return {"answer": "Quillpad refunds annual plans within 14 days. [billing-02]", "sources": ["billing-02"]}


def cites_expected_source(*, input, output, expected_output=None, **kwargs):
    ok = expected_output is not None and expected_output["source"] in output["sources"]
    return Evaluation(name="cites-expected-source", value=1.0 if ok else 0.0, data_type="BOOLEAN")


def pass_rate(*, item_results, **kwargs):
    values = [e.value for r in item_results for e in r.evaluations if e.name == "cites-expected-source"]
    return Evaluation(name="pass-rate", value=sum(values) / max(len(values), 1))


dataset = langfuse.get_dataset("support-golden")
result = dataset.run_experiment(
    name="support-answer prompt v8",
    task=task,
    evaluators=[cites_expected_source],
    run_evaluators=[pass_rate],
    max_concurrency=8,
)
print(result.format())
```

```mermaid
sequenceDiagram
    participant R as run_experiment
    participant T as task(item)
    participant E as evaluators
    participant L as Langfuse
    loop every item, up to max_concurrency at a time
        R->>T: item
        T-->>R: output (traced as one trace per item)
        R->>E: input, output, expected_output
        E-->>R: Evaluation scores
        R->>L: trace + scores linked to the dataset run
    end
    R->>E: run_evaluators(item_results)
    R->>L: run-level scores
    R-->>R: ExperimentResult (format, dataset_run_url)
```

| Piece | Signature | Notes |
| --- | --- | --- |
| task | `task(*, item, **kwargs)` | Receives a dataset item (or a dict for local data). Exceptions are isolated per item. |
| item evaluator | `fn(*, input, output, expected_output=None, metadata=None, **kwargs) -> Evaluation` | Can be sync or async; can return a list of evaluations. |
| run evaluator | `fn(*, item_results, **kwargs) -> Evaluation` | Aggregates: pass rate, mean, worst case. |
| local data | `langfuse.run_experiment(name=..., data=[{"input": ..., "expected_output": ...}], task=...)` | Same API without a stored dataset; useful in unit tests. |

### 5.4 Building Datasets from Production

The best test cases are real requests that went wrong. Turn a trace into an item and keep the link back:

```python
langfuse.create_dataset_item(
    dataset_name="support-golden",
    input={"question": "Can I get my money back for a monthly plan?"},
    expected_output={"source": "billing-02", "note": "monthly plans are not refunded"},
    source_trace_id="7d3f1c2a9b8e4f60a1b2c3d4e5f60718",
    metadata={"origin": "user-feedback=0", "added_by": "support-team"},
)
```

A steady loop: filter traces with `user-feedback = 0` or a low judge score, review them in an annotation queue, write the correct expected output, add them to the dataset. Each production failure becomes a permanent regression test.

### 5.5 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Scores without a score config | `Helpful`, `helpful` and `is_helpful` as three separate charts | Create score configs and pass `config_id`. |
| Trusting an uncalibrated judge | Scores move while users see no change, or the reverse | Compare the judge with human labels before using it as a gate. |
| Judge on 100% of traffic with an expensive model | Judge spend rivals the application's own model spend | Sample, filter to the interesting traces, use a cheaper judge for screening. |
| Dataset built only from synthetic questions | Experiments pass, production fails | Seed from production traces and keep adding failures. |
| `max_concurrency` higher than the provider rate limit | `429 Too Many Requests`, items fail | Lower concurrency, or add retries in the task. |

### 5.6 Best Practices

- **One score name, one meaning, one config**: dashboards are only comparable if names are stable.
- **Cheap checks in code, semantic checks in judges**: do not pay a model to check that JSON parses.
- **Every production failure becomes a dataset item**: the dataset is the memory of what broke before.
- **Compare runs, not single numbers**: an experiment is a diff against the previous run on the same items.

### 5.7 Hands-on Exercise

Create a 10-item `support-golden` dataset from the starter's knowledge base and run an experiment.

1. For each article in `data/kb.json`, write one or two questions and set `expected_output={"source": "<doc id>"}`.
2. Run the experiment from 5.3 with a `task` that calls `SupportAssistant.answer` (build it as `tests/test_pipeline_tracing.py::make_assistant` does) and returns `{"answer": ..., "sources": ...}`.
3. Change `retrieve(..., k=2)` to `k=1` and run again.

Expected output: two runs on the dataset page with per-item `cites-expected-source` scores and a run-level `pass-rate`; the comparison view shows which questions changed between `k=2` and `k=1`.

[Back to top ⤴️](#-table-of-contents)

---

## 6. Stage 6: Self-Hosting, the Public API and Production Operations

This stage treats Langfuse as a production dependency: how the platform is built, how to run it yourself, how to read data back out, and how to keep cost and data volume under control. Prerequisite: Stages 1-5 and working knowledge of Docker or Kubernetes. Afterwards you can deploy a self-hosted Langfuse, size its stores, export data through the public API, and set retention and access rules.

```mermaid
flowchart LR
    SDK["SDKs and OTLP exporters"] --> Web["langfuse-web: UI, public API, ingestion endpoints"]
    Web --> S3["S3-compatible blob storage: raw events, media, exports"]
    Web --> Redis["Redis or Valkey: queues and cache"]
    Redis --> Worker["langfuse-worker: async processing, evals, exports"]
    Worker --> S3
    Worker --> CH["ClickHouse: traces, observations, scores"]
    Web --> CH
    Web --> PG["Postgres: users, projects, prompts, datasets, config"]
    Worker --> PG
```

### 6.1 The v3 Architecture

| Component | Stores or does | Scale with | Failure impact |
| --- | --- | --- | --- |
| `langfuse-web` | UI, public API, ingestion endpoints (port 3000) | request rate; stateless, run several replicas | UI and ingestion down; SDKs buffer briefly then drop |
| `langfuse-worker` | Processes queued events into ClickHouse, runs evaluators and exports | ingestion volume; stateless | Traces appear late; nothing is lost while S3 and Redis hold the events |
| Postgres | Transactional data: users, orgs, projects, API keys, prompts, datasets, score configs | small; standard HA Postgres | Logins, prompt fetches (SDK cache and fallback cover this), config changes fail |
| ClickHouse | Analytical data: traces, observations, scores | event volume and retention | Trace views and dashboards fail |
| Redis / Valkey | Queues between web and worker, caches | throughput | Ingestion stalls |
| S3 / blob storage | Raw ingested events, media uploads, batch exports | volume and retention | Ingestion fails; this is the durability layer |

The split is what lets v3 absorb spikes: web writes the raw event to S3 and a queue entry to Redis and returns, and the worker catches up at its own pace.

### 6.2 Running It: Docker Compose and Kubernetes

```bash
# Local or a single VM: everything in one compose file
git clone https://github.com/langfuse/langfuse.git && cd langfuse
docker compose up -d
docker compose ps        # langfuse-web, langfuse-worker, postgres, clickhouse, redis, minio

# Kubernetes: the official Helm chart
helm repo add langfuse https://langfuse.github.io/langfuse-k8s
helm repo update
helm install langfuse langfuse/langfuse -n langfuse --create-namespace -f values.yaml
```

For production, change the defaults the compose file ships for convenience: set `NEXTAUTH_SECRET`, `SALT` and `ENCRYPTION_KEY` to generated secrets, use managed Postgres and object storage, run ClickHouse with replication (or a managed ClickHouse), put TLS in front of `langfuse-web`, and disable open sign-up once your SSO is configured.

### 6.3 Reading Data Back: Observations API v2 and Metrics API v2

The public API uses the same key pair as the SDK (Basic auth). For trace data, read observations; for aggregates, use the metrics API instead of paginating raw rows.

```bash
AUTH="$LANGFUSE_PUBLIC_KEY:$LANGFUSE_SECRET_KEY"

# Health of a self-hosted instance
curl -s "$LANGFUSE_BASE_URL/api/public/health"

# Observations of one trace (cursor-paginated)
curl -s -u "$AUTH" "$LANGFUSE_BASE_URL/api/public/v2/observations?traceId=7d3f1c2a9b8e4f60a1b2c3d4e5f60718"
```

```python
from langfuse import get_client

langfuse = get_client()

page = langfuse.api.observations.get_many(trace_id="7d3f1c2a9b8e4f60a1b2c3d4e5f60718")
for obs in page.data:
    print(obs.name, obs.type)
```

Ingestion is asynchronous, so a read immediately after `flush()` may return nothing; poll with a deadline. For per-model or per-user cost and usage over time, call the Metrics API (`langfuse.api.metrics`) with dimensions and a time range rather than summing observations yourself.

### 6.4 Sizing, Retention and Access Control

The trace store grows with traffic times payload size times retention. Estimate before you deploy:

| Input | Example | Effect |
| --- | --- | --- |
| Requests per day | 200,000 | Number of traces |
| Observations per trace | 5 | Rows in ClickHouse |
| Average stored input + output per observation | 4 KB | Dominates disk; masking and capture settings change it most |
| Retention | 30 days | Multiplies everything above |
| Rough total | 200,000 x 5 x 4 KB x 30 = about 120 GB before compression | ClickHouse compresses text well; plan disk for the uncompressed figure plus headroom |

```mermaid
stateDiagram-v2
    [*] --> Ingested: SDK export accepted
    Ingested --> Queued: raw event in blob storage, job in Redis
    Queued --> Stored: worker writes ClickHouse rows
    Stored --> Scored: online evaluators and feedback add scores
    Scored --> Expired: project retention period passes
    Stored --> Expired: project retention period passes
    Expired --> [*]: rows and media deleted
```

Access control is layered. Organisation and project roles (owner, admin, member, viewer) decide who can read traces and edit prompts; SSO with your identity provider replaces passwords; API keys are per project and carry full project read and write access, so store them in a secret manager and rotate them like database credentials. Set a retention period per project so that user content is deleted on schedule, and keep projects that hold regulated data separate from experimentation projects.

### 6.5 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Default secrets from the compose file in production | Anyone who knows the defaults can forge sessions | Generate `NEXTAUTH_SECRET`, `SALT`, `ENCRYPTION_KEY`; never reuse the examples. |
| Too few workers | Traces appear minutes late; Redis queue length keeps growing | Scale `langfuse-worker` replicas; watch queue depth. |
| ClickHouse disk without retention | Disk full, ingestion stops | Set data retention per project; size disks for volume times retention. |
| Polling legacy trace list endpoints for dashboards | Slow responses, data minutes behind | Use Observations API v2 and Metrics API v2. |

### 6.6 Best Practices

- **Treat S3 and Redis as part of the ingestion path**: their health is your ingestion health.
- **Keep web and worker stateless and replicated**: they are the easy parts to scale.
- **Set retention deliberately**: traces hold user content; keep them as long as you need and no longer.
- **Use SSO and project-level roles**: secret keys and trace content are sensitive.

### 6.7 Hands-on Exercise

Run Langfuse locally with Docker Compose and point the starter at it.

1. Start Langfuse (6.2), create a project and keys, set `LANGFUSE_BASE_URL=http://localhost:3000`.
2. Send 20 requests to the starter's `/ask`, then stop `langfuse-worker` with `docker compose stop langfuse-worker` and send 20 more.
3. Start the worker again.

Expected output: the second 20 traces do not appear while the worker is stopped and all appear after it restarts, which shows the queue-based ingestion from 6.1. Then read one trace's observations with the curl command from 6.3.

[Back to top ⤴️](#-table-of-contents)

---

## M1. Masterclass: How a Span Becomes an Observation

### M1.1 How It Works Internally

The SDK is a thin layer over OpenTelemetry. Knowing the path a span takes explains most "my trace looks wrong" bugs.

```mermaid
flowchart TD
    A["start_as_current_observation(as_type='generation')"] --> B["OTel tracer starts span, sets langfuse.observation.type"]
    B --> C["update(...): mask() then JSON-encode into langfuse.observation.* attributes"]
    C --> D["propagate_attributes context adds user.id, session.id, langfuse.trace.* to the span"]
    D --> E["span.end()"]
    E --> F["Langfuse span processor: should_export_span filter"]
    F --> G["Media handling, mask_otel_spans patches"]
    G --> H["BatchSpanProcessor queue, flush_at / flush_interval"]
    H --> I["OTLP/HTTP POST /api/public/otel/v1/traces"]
    I --> J["Server: map OTel attributes to observation fields"]
    J --> K["Root observation supplies trace name, input, output, user, session"]
```

| Stage | Where it can go wrong | How to see it |
| --- | --- | --- |
| Span start | Wrong parent because context was lost (threads, queues) | Orphan traces with one observation |
| Attribute write | `mask` raising, huge inputs | `LANGFUSE_DEBUG=true` logs; slow requests |
| Export filter | Third-party spans dropped by `should_export_span` | Spans visible in APM, missing in Langfuse |
| Batch queue | Process exits before flush | Missing tail of the trace |
| Transport | Wrong base URL, keys, proxy | `401`, `404`, timeouts in debug logs |
| Server mapping | Attribute names not recognised | Generation shows no model or usage |

### M1.2 Worked Example: Inspecting the Wire Format

The starter's tests read the exact attributes the server receives. Run this in a Python shell from the repo root to print them for one request:

```python
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.config import load_settings
from app.llm import FakeLLM
from app.observability import build_langfuse
from app.pipeline import SupportAssistant
from app.retriever import load_docs

exporter = InMemorySpanExporter()
settings = load_settings({"LANGFUSE_PUBLIC_KEY": "pk-lf-local", "LANGFUSE_SECRET_KEY": "sk-lf-local"})
langfuse = build_langfuse(settings, span_exporter=exporter, tracer_provider=TracerProvider())

SupportAssistant(langfuse, load_docs(), FakeLLM()).answer("How do I export notes?", user_id="u-1")
langfuse.flush()

for span in exporter.get_finished_spans():
    print(span.name, dict(span.attributes))
```

You will see `langfuse.observation.type`, `langfuse.observation.input` and `output` as JSON strings, `langfuse.observation.usage_details` and `cost_details` on the generation, `user.id` on every span, and `langfuse.environment` and `langfuse.release`. This is the contract any OTLP producer (Stage 3.4) must follow to get the same result in the UI.

### M1.3 Trade-offs

| Choice | Benefit | Cost |
| --- | --- | --- |
| Langfuse SDK on the global provider | One context, one tree with APM spans | Sampling and processors are shared with other exporters |
| Separate `tracer_provider` | Isolation from other OTel config | Context still shared; possible broken trees |
| Raw OTLP without the SDK | Any language, any collector | No prompt fetching, masking helpers or experiments |
| Collector in between | Fan-out, tail sampling, central masking | Another service to run |

### M1.4 Production Checklist

- [ ] One client per process, built at startup, `shutdown()` on exit.
- [ ] Trace attributes set before the root observation.
- [ ] Context copied into thread pools; ids passed through queues.
- [ ] `mask` fails closed; `mask_otel_spans` used if third-party instrumentors run.
- [ ] Export filter reviewed: LLM spans in, HTTP and DB spans out (unless you want them).
- [ ] Trace-shape tests with an in-memory exporter in CI.

[Back to top ⤴️](#-table-of-contents)

---

## M2. Masterclass: Experiment-Driven Release Gates

### M2.1 How It Works Internally

A release gate runs an experiment on a fixed dataset for the candidate change, compares the run-level scores with thresholds or with the last production run, and fails CI when quality drops.

```mermaid
flowchart LR
    PR["Pull request changes prompt, model or retrieval"] --> CI["CI job"]
    CI --> X["run_experiment on support-golden"]
    X --> S["Run evaluators: pass rate, mean groundedness"]
    S --> C{"Above thresholds?"}
    C -->|yes| OK["Gate passes, link to the dataset run in the PR"]
    C -->|no| RE["raise RegressionError: job fails"]
```

### M2.2 Worked Example

```python
# ci/gate.py: run with `python ci/gate.py` in a job that has Langfuse keys
from langfuse import Evaluation, RegressionError, get_client

THRESHOLDS = {"pass-rate": 0.9}


def task(*, item, **kwargs):
    from app.llm import FakeLLM
    from app.pipeline import SupportAssistant
    from app.retriever import load_docs

    result = SupportAssistant(get_client(), load_docs(), FakeLLM()).answer(item.input["question"])
    return {"answer": result.answer, "sources": result.sources}


def cites_expected_source(*, output, expected_output=None, **kwargs):
    ok = bool(expected_output) and expected_output["source"] in output["sources"]
    return Evaluation(name="cites-expected-source", value=1.0 if ok else 0.0, data_type="BOOLEAN")


def pass_rate(*, item_results, **kwargs):
    values = [e.value for r in item_results for e in r.evaluations if e.name == "cites-expected-source"]
    return Evaluation(name="pass-rate", value=sum(values) / max(len(values), 1))


def main() -> None:
    langfuse = get_client()
    result = langfuse.get_dataset("support-golden").run_experiment(
        name="ci-gate", task=task, evaluators=[cites_expected_source], run_evaluators=[pass_rate]
    )
    print(result.format())
    rate = next(e.value for e in result.run_evaluations if e.name == "pass-rate")
    if rate < THRESHOLDS["pass-rate"]:
        raise RegressionError(result=result, metric="pass-rate", value=rate, threshold=THRESHOLDS["pass-rate"])
    langfuse.flush()


if __name__ == "__main__":
    main()
```

`RegressionError` is also what the official `langfuse/experiment-action` GitHub Action looks for to fail a workflow and annotate the pull request.

### M2.3 Trade-offs

| Gate style | Catches | Misses | Cost per run |
| --- | --- | --- | --- |
| Absolute thresholds | Big regressions | Slow drift above the threshold | dataset size x model calls |
| Compare with last production run | Any significant drop | Noise on small datasets | same, plus a stored baseline |
| Deterministic evaluators only | Format, citation, routing bugs | Semantic quality | almost free |
| LLM judge evaluators | Semantic quality | Judge drift | judge calls on top |

### M2.4 Production Checklist

- [ ] Dataset covers every intent and every past incident.
- [ ] Gate uses deterministic evaluators first and a calibrated judge second.
- [ ] Thresholds stored in the repo and reviewed like code.
- [ ] CI keys come from a project dedicated to experiments.
- [ ] Concurrency below the provider's rate limit.

[Back to top ⤴️](#-table-of-contents)

---

## M3. Masterclass: Blueprint: the Instrumented Support Assistant

### M3.1 Architecture

The starter project is a reference for a traced LLM service. Every concept from Stages 1-5 appears in it once.

```mermaid
flowchart TD
    Client["Client"] -->|"POST /ask"| API["FastAPI create_app()"]
    API --> SA["SupportAssistant.answer"]
    SA --> PA["propagate_attributes: user, session, tags"]
    PA --> Root["support-request (agent)"]
    Root --> Ret["retrieve-docs (retriever)"]
    Root --> Prompt["resolve_prompt: Langfuse or fallback"]
    Root --> Gen["generate-answer (generation) + usage + cost + prompt link"]
    Root --> Guard["output-guardrail (guardrail)"]
    SA --> Scores["ScoreSink: groundedness, cites-sources, answer-type"]
    Client -->|"POST /feedback"| FB["user-feedback score"]
    Scores --> LF["Langfuse"]
    FB --> LF
    Root --> LF
```

### M3.2 Worked Example: Request to Dashboard

```bash
uvicorn --factory app.main:create_app --port 8000 &
for q in "How do refunds work?" "How do I export notes?" "zzzz"; do
  curl -s localhost:8000/ask -H 'content-type: application/json' \
    -d "{\"question\":\"$q\",\"user_id\":\"u-1\",\"session_id\":\"demo\"}"
  echo
done
```

In Langfuse: the Sessions view shows the three traces of session `demo`; the third has `answer-type = handoff` and empty sources; the generation of each trace has cost from `app/pricing.py`; the user page for `u-1` totals cost and scores.

| Component | Stage it demonstrates | File |
| --- | --- | --- |
| One client per process, disabled mode | 1.6 | `app/observability.py` |
| Trace attributes before the root | 2.5 | `app/pipeline.py` |
| Observation types | 2.3 | `app/pipeline.py` |
| Usage and cost for a private model | 2.4 | `app/pricing.py` |
| PII masking | 3.5 | `app/masking.py` |
| Prompt with fallback and link | 4.2, 4.3 | `app/prompts.py` |
| Code scores and user feedback | 5.1 | `app/evaluators.py`, `app/main.py` |
| Trace-shape tests | 2.10 | `tests/test_pipeline_tracing.py` |

### M3.3 Trade-offs

| Decision in the starter | Alternative | Why the starter chose it |
| --- | --- | --- |
| Fake LLM | Real provider | Tests and CI run offline and deterministically |
| Scores after the trace closes | Scores inside the spans | Scoring never delays or breaks the answer |
| `ScoreSink` protocol | Calling `create_score` directly | Tests can assert on scores without a server |
| `uvicorn --factory` | Module-level `app` | No client is built as an import side effect |

### M3.4 Production Checklist

- [ ] Replace `FakeLLM` with the provider, through the `langfuse.openai` drop-in or with explicit generation spans.
- [ ] Load prompts from Langfuse with fallbacks and warm the cache at startup.
- [ ] Add managed LLM-as-a-judge evaluators for faithfulness on a sample of traffic.
- [ ] Gate prompt promotions with the M2 experiment.
- [ ] Set environment, release and retention; review masking rules with your privacy team.

[Back to top ⤴️](#-table-of-contents)

---

## 7. Stage 7: Staff Langfuse LLM Observability Engineer Interview Handbook & Cheatsheet

### 7.1 Core Concepts (Q1-Q6)

#### Q1. What is the difference between a trace, an observation and a generation in Langfuse?

A trace is one end-to-end operation, identified by a W3C trace id. Observations are the timed steps inside it, organised as a tree, each an OpenTelemetry span with a Langfuse type. A generation is an observation of type `generation` that represents one model call and carries model-specific fields: model name and parameters, usage, cost, completion start time and a prompt link. In the current SDK you never create the trace directly; the first observation without a parent is its root, and the trace's name, input, output, user and session come from it.

#### Q2. Why does Langfuse build on OpenTelemetry instead of a custom protocol?

Three reasons. Context propagation is solved: OTel already carries the current span through contextvars, async code and, with `traceparent`, across HTTP services, so LLM spans nest correctly inside existing traces. Instrumentation is shared: any library that emits OTel spans with GenAI attributes (OpenInference, OpenLLMetry, Pydantic AI, LiteLLM, the Vercel AI SDK) can feed Langfuse without a Langfuse-specific integration. And the pipeline is standard: batching, retries, collectors and tail sampling are existing OTel components.

The cost is that OTel concepts leak into the Langfuse API. Sampling is a property of the tracer provider, attributes must be scalars (so inputs and outputs are JSON strings), and a shared global provider means other exporters' settings can affect Langfuse. The 3.x to 4.x changes (`propagate_attributes`, the export filter) are largely about making those interactions explicit.

#### Q3. How should you choose between `@observe`, `start_as_current_observation` and `start_observation`?

Use `@observe` for whole functions: it is the least code and cannot forget to end the span. Use `start_as_current_observation` as a context manager for a block inside a function or when you need the observation object (to update fields, read its id, score it). Use `start_observation` plus an explicit `end()` when the start and the end happen in different places, such as callbacks or long-running jobs, because it neither becomes current nor ends by itself. All three produce the same kind of span, so they mix freely in one tree.

#### Q4. Why must `propagate_attributes` be entered before the work starts?

User id, session id, tags and trace metadata are attributes on each span, not a property of a separate trace record. `propagate_attributes` sets them on the current span and on spans created later inside its block; spans that already ended never receive them. Aggregations such as cost per user only count observations that carry the attribute, so entering the context late undercounts silently. Wrapping the root observation is the safe default.

#### Q5. How does Langfuse compute the cost of a generation?

If the generation carries `cost_details`, those values are used. Otherwise Langfuse matches the model name against its model definitions (built-in ones for major providers, plus custom ones you add per project) and multiplies usage by the price per unit for each usage type. If usage was not sent, it can tokenize input and output with the model's tokenizer for supported models. If the model does not match any definition, cost stays empty. Prices are applied at ingestion, so changing a price does not rewrite history.

#### Q6. What are the score data types and when do you use each?

NUMERIC for continuous measures (a groundedness ratio, a judge's 1-5 rating), BOOLEAN for pass/fail checks and thumbs up or down, CATEGORICAL for labels such as "answered" vs "handoff" or an error class. TEXT and CORRECTION hold annotator notes and corrected outputs. Score configs fix the name, type and allowed range or categories, so several producers emit comparable values.

### 7.2 Internals & Performance (Q7-Q10)

#### Q7. What happens between `span.end()` and the trace appearing in the UI?

The span goes to Langfuse's span processor, which applies the export filter and export-stage masking, then into an OTel batch queue. A background thread exports batches over OTLP/HTTP when `flush_at` spans are queued or `flush_interval` seconds pass. On a self-hosted v3 server, the web container writes the raw event to blob storage and enqueues it in Redis; the worker processes it into ClickHouse. Only then do the UI and read APIs show it. So latency to visibility is the batch interval plus server processing, and `flush()` guarantees delivery, not visibility.

#### Q8. What is the performance overhead of tracing a request?

On the request thread: creating spans, running `mask`, and JSON-encoding inputs and outputs. For typical payloads that is microseconds to low milliseconds per observation, far below one LLM call. Network I/O happens on a background thread. The overhead grows with payload size, so the expensive cases are capturing large arguments with `@observe`, inlining base64 media, or a slow masking function. Disable capture for large objects, use `LangfuseMedia`, and keep masking regex-based and precompiled.

#### Q9. Why does `ThreadPoolExecutor.map` break the trace tree, and how do you fix it?

The current span lives in a `contextvar`. Worker threads start with a fresh context, so a decorated function running in a pool sees no parent and opens a new trace for each call. `asyncio` tasks copy the context on creation, so they are not affected. The fix is to submit `contextvars.copy_context().run` with the function, one copy per task, because a single `Context` cannot be entered by two threads at once.

#### Q10. How does sampling work, and what is a subtle way it fails?

`sample_rate` sets a ratio-based sampler on the tracer provider the SDK creates, so the keep or drop decision is made once per trace at the root, and traces are complete or absent. Two subtleties: an unsampled trace still has a trace id, so code that scores every request creates scores for traces that were never stored; and if you pass your own `tracer_provider` or another library registered the global provider first, `sample_rate` does not configure it, so everything is exported anyway. Check `is_recording()` before scoring and configure the sampler on the provider you actually use.

### 7.3 Architecture & Design (Q11-Q13)

#### Q11. Design observability for an agent platform used by 20 product teams.

Start with conventions, because the tool is only as useful as the consistency of the data. Fix observation types for roles (`agent`, `tool`, `retriever`, `guardrail`), a naming scheme for steps, a shared list of trace attributes (`user_id` as an internal id, `session_id` per conversation, `tags` for feature and tenant tier) and score configs for shared scores. Ship them as a small internal library that wraps `get_client()`, `propagate_attributes` and the masking function, so teams cannot drift.

Then the topology: one Langfuse project per product (access control and prompt isolation), environments inside each project, a Collector if services are polyglot, and the export filter left at its default so HTTP and DB spans stay in APM. Add trace-shape tests to the shared library's template repo and an experiment gate for prompt changes. Finally, set retention per project and budget judge evaluations with sampling.

| Concern | Decision |
| --- | --- |
| Isolation | Project per product; environment attribute per stage |
| Consistency | Shared wrapper library; score configs |
| Privacy | `mask` in the wrapper; `mask_otel_spans` for third-party instrumentors |
| Cost of evaluation | Code checks inline; sampled managed judges |
| Change safety | Prompt labels plus experiment gate in CI |

#### Q12. When would you self-host Langfuse instead of using Cloud?

Self-host when data residency or network isolation requires it (air-gapped environments, data that may not leave your cloud account), or when volume and in-house operations skills make the infrastructure cheaper than usage pricing. Use Cloud otherwise: v3 self-hosting means running and upgrading Postgres, ClickHouse, Redis and object storage, and ClickHouse in particular needs real operational care at volume. The SDKs and APIs are the same, so starting on Cloud and moving later is a configuration change plus a data migration decision.

#### Q13. How do prompt labels and the SDK cache interact during a rollback?

Moving the `production` label to an older version is instant on the server. Each process keeps serving its cached version until the entry expires, then gets the new one (served stale while refreshing). So a rollback reaches the fleet within one cache TTL, and that TTL is your rollback latency. Pick it deliberately (60-300 seconds is common), and for emergencies have a way to restart pods or call `clear_prompt_cache()`.

### 7.4 Scenario & Debugging Questions (Q14-Q20)

#### Q14. Traces from a Celery worker appear as separate traces instead of under the API request. Walk me through it.

Diagnosis: Celery runs the task in another process, so the OTel context of the API request does not travel with the message. Confirm in the UI that the worker trace has its own trace id and no parent. Fix: when enqueuing, put `get_current_trace_id()` and `get_current_observation_id()` in the task headers or arguments, and start the worker's root observation with `trace_context={"trace_id": ..., "parent_span_id": ...}`. Alternatively, use an OTel Celery instrumentation that propagates `traceparent` in message headers. Prevent a repeat with a shared enqueue helper that always attaches the context, and a test that runs a task eagerly and asserts both spans share a trace id.

#### Q15. The finance team says LLM spend in Langfuse is 30% lower than the provider invoice. What do you check?

Work from coverage to pricing. First, coverage: are all call sites traced (a direct provider call that bypasses the drop-in, a batch job without Langfuse)? Is sampling below 1.0? Are streaming generations missing usage because the stream was not asked to include it? Second, attribution: if the comparison is per user, were trace attributes set late, so some generations lack `user_id`? Third, pricing: do model names match model definitions (deployment names and provider prefixes often do not), and do cached-input or reasoning tokens have their own price? Fix each gap, and add a reconciliation job that compares daily totals from the Metrics API with the provider's usage export and alerts on drift.

#### Q16. Generations show the wrong prompt version after a release. How do you debug it?

Check whether the generation is linked to a fallback (look for your own `prompt_fallback` metadata, or a missing link): a cold start while Langfuse was unreachable serves the fallback. Then check labels: is the service fetching `production` while the new version was only labelled `staging`? Then check the cache: within one TTL after a label move, processes still serve the previous version. Finally, check the link itself: integrations need the prompt passed (`langfuse_prompt=` for the OpenAI drop-in, `prompt=` on generations). Prevent it with a startup log line of the resolved prompt name, version and fallback flag, and an alert on the fallback rate.

#### Q17. A serverless function's traces are missing their last observations, but only sometimes. Why?

The function returns before the background exporter has sent the final batch, and the platform freezes or kills the execution environment right after the response. Spans that ended late in the invocation are still in the queue. It is intermittent because a warm container sometimes survives long enough for the next interval flush. Fix: call `get_client().flush()` at the end of every invocation (before returning the response), and for platforms with a shutdown hook, call `shutdown()` there too. Prevent a repeat by putting the flush in the shared handler wrapper rather than in each function.

#### Q18. After adding OpenInference instrumentation, Langfuse shows duplicate generations for every LLM call. What happened?

Two integrations are tracing the same call: for example the `langfuse.openai` drop-in and an OpenInference OpenAI instrumentor, both producing a generation span for one request. The tree shows two sibling or nested generations with the same input and the cost doubles in dashboards. Pick one per provider: keep the instrumentor if you want framework-wide OTel coverage, or keep the drop-in and do not instrument that library. If both must stay for a migration period, drop one source with a custom `should_export_span` keyed on the instrumentation scope name.

#### Q19. Users report the assistant is slow, but Langfuse shows generation latency is fine. How do you find the time?

Open a slow trace's timeline and look at the gaps: time between child observations is untraced work. Common culprits are retrieval or database calls without spans, prompt fetches on a cold cache (the first `get_prompt` per process blocks on the network), synchronous scoring or logging, and queueing before the handler runs, which only your APM sees. Compare the root observation's duration with the HTTP server span in your APM: if APM is much longer, the time is outside the traced code. Add spans for the untraced steps, warm the prompt cache at startup and check `completion_start_time` to separate time to first token from total generation time for streaming responses.

#### Q20. Legal asks you to guarantee that no email addresses reach Langfuse. What do you implement and what do you tell them?

Implement defence in depth: a `mask` function on the client that redacts emails in every SDK-set value, a `mask_otel_spans` hook for attributes written by third-party instrumentation, `capture_input=False` on functions whose arguments are raw user records, internal ids instead of emails for `user_id`, and no PII in `propagate_attributes` metadata or baggage. Back it with tests that send known PII through the pipeline and assert it is absent from exported attributes, as the starter's `test_mask_redacts_pii_before_export` does.

Tell them what it does not guarantee. Regex masking catches common formats, not every way a person can write an address, and model outputs can reconstruct data. If the requirement is absolute, do not send user content at all (record lengths, hashes or classifications instead), or self-host so the data stays in your controlled environment, and set retention so whatever is stored expires.

### 7.5 Staff Cheatsheet

| Need | Langfuse answer | Gotcha |
| --- | --- | --- |
| Trace a function | `@observe(name=..., as_type=...)` | Captures arguments; disable for large objects |
| Trace a block | `with langfuse.start_as_current_observation(...)` | Need the object for `update()` and `id` |
| Span ending elsewhere | `start_observation(...)` then `.end()` | Never ends on its own |
| User, session, tags | `with propagate_attributes(...)` | Enter before the root |
| Model call | `as_type="generation"`, `model`, `usage_details`, `cost_details` | Unknown model names get no inferred cost |
| TTFT | `completion_start_time` | Timezone-aware datetime |
| Cross-process trace | `trace_context={"trace_id", "parent_span_id"}` | Pass both ids through the queue |
| Deterministic trace id | `create_trace_id(seed=order_id)` | Same seed, same id, forever |
| Threads | `copy_context().run` per task | `map` without it orphans spans |
| PII | `mask=`, `mask_otel_spans=` | Fail closed |
| Volume | `sample_rate`, `should_export_span` | Sampler only on the SDK-created provider |
| Prompt | `get_prompt(name, label=..., fallback=...)` | First fetch per process blocks |
| Score | `create_score(name, value, data_type, trace_id, observation_id)` | Unsampled traces still have ids |
| Experiment | `dataset.run_experiment(name, task, evaluators, run_evaluators)` | Respect provider rate limits |
| Short-lived process | `flush()` / `shutdown()` | Delivery is not visibility |

[Back to top ⤴️](#-table-of-contents)

---

## 🧪 Example Projects

| Project | Builds on | What you practise | Stretch goal |
| --- | --- | --- | --- |
| [Starter support assistant](./app) (in this repo) | [Stage 1](#1-stage-1-llm-observability-foundations-and-the-langfuse-data-model), [Stage 2](#2-stage-2-instrumenting-code-with-the-python-sdk), [Stage 3](#3-stage-3-integrations-opentelemetry-and-data-hygiene) | Trace tree, propagation, usage and cost, masking, scores, trace-shape tests | Swap `FakeLLM` for a real provider through `langfuse.openai` |
| Traced RAG over your docs | [2.3](#23-choosing-observation-types), [2.4](#24-generations-model-usage-cost-and-time-to-first-token) | `retriever` and `embedding` observations, cost per query | Compare two chunk sizes with an experiment |
| LangGraph agent with tools | [3.2](#32-langchain-and-langgraph), [2.7](#27-errors-levels-and-status-messages) | Callback handler, tool errors as levels | Annotation queue for failed tool calls |
| Polyglot pipeline | [2.8](#28-distributed-tracing-and-deterministic-trace-ids), [3.4](#34-sending-otlp-directly-from-any-language) | Go service exporting OTLP, Python worker continuing the trace | Collector with tail sampling |
| Prompt release workflow | [Stage 4](#4-stage-4-prompt-management), [M2](#m2-masterclass-experiment-driven-release-gates) | Labels, rollback, experiment gate in CI | Prompt change notifications to chat |
| Feedback-to-dataset loop | [5.4](#54-building-datasets-from-production) | User feedback scores, dataset items from traces | Weekly automated dataset refresh |
| Cost reconciliation job | [6.3](#63-reading-data-back-observations-api-v2-and-metrics-api-v2), [Q15](#q15-the-finance-team-says-llm-spend-in-langfuse-is-30-lower-than-the-provider-invoice-what-do-you-check) | Metrics API, provider usage exports | Alert on drift above 5% |
| Self-hosted Langfuse on Kubernetes | [Stage 6](#6-stage-6-self-hosting-the-public-api-and-production-operations) | Helm, managed Postgres and ClickHouse, retention | Load test ingestion and size workers |

## 📝 Cheat Sheets

### CLI / Commands

```bash
# SDK
pip install "langfuse>=5.1,<6"
pip install openai langchain-openai             # optional integrations
python -c "from langfuse import get_client; print(get_client().auth_check())"

# Environment
export LANGFUSE_PUBLIC_KEY=pk-lf-... LANGFUSE_SECRET_KEY=sk-lf-...
export LANGFUSE_BASE_URL=https://cloud.langfuse.com     # US: https://us.cloud.langfuse.com
export LANGFUSE_TRACING_ENVIRONMENT=production LANGFUSE_RELEASE=$(git rev-parse --short HEAD)
export LANGFUSE_SAMPLE_RATE=1.0 LANGFUSE_DEBUG=true

# Starter project
pip install -r requirements.txt -r requirements-dev.txt
pytest -q && ruff check .
uvicorn --factory app.main:create_app --host 0.0.0.0 --port 8000
docker build -t learn-langfuse . && docker run --rm -p 8000:8000 --env-file .env learn-langfuse

# Self-hosting
git clone https://github.com/langfuse/langfuse.git && cd langfuse && docker compose up -d
helm repo add langfuse https://langfuse.github.io/langfuse-k8s && helm install langfuse langfuse/langfuse

# Public API
curl -s "$LANGFUSE_BASE_URL/api/public/health"
curl -s -u "$LANGFUSE_PUBLIC_KEY:$LANGFUSE_SECRET_KEY" "$LANGFUSE_BASE_URL/api/public/v2/observations?traceId=<id>"
```

### Python SDK Quick Reference

| Task | Code |
| --- | --- |
| Client | `langfuse = get_client()` or `Langfuse(public_key=..., secret_key=..., base_url=...)` |
| Decorate | `@observe(name="step", as_type="tool")` |
| Block | `with langfuse.start_as_current_observation(name="step", as_type="span") as s:` |
| Update current | `langfuse.update_current_span(output=...)`, `update_current_generation(usage_details=...)` |
| Trace attributes | `with propagate_attributes(user_id=..., session_id=..., tags=[...]):` |
| Ids | `langfuse.get_current_trace_id()`, `get_current_observation_id()`, `create_trace_id(seed=...)` |
| Continue a trace | `start_as_current_observation(..., trace_context={"trace_id": t, "parent_span_id": p})` |
| Event | `langfuse.create_event(name="cache-miss")` |
| Score | `s.score(...)`, `s.score_trace(...)`, `langfuse.create_score(...)` |
| Prompt | `p = langfuse.get_prompt("name", fallback="...")`; `p.compile(**vars)`; `p.config` |
| Create prompt | `langfuse.create_prompt(name=..., prompt=..., labels=["production"], type="text")` |
| Dataset | `langfuse.create_dataset(name=...)`, `create_dataset_item(dataset_name=..., input=..., expected_output=...)` |
| Experiment | `langfuse.get_dataset("d").run_experiment(name=..., task=..., evaluators=[...])` |
| OpenAI | `from langfuse.openai import openai` |
| LangChain | `config={"callbacks": [CallbackHandler()]}` |
| Flush | `langfuse.flush()`; `langfuse.shutdown()` at exit |

## 📚 Resources

- [Langfuse documentation](https://langfuse.com/docs)
- [Python SDK overview](https://langfuse.com/docs/observability/sdk/overview)
- [Python SDK API reference](https://python.reference.langfuse.com)
- [Public REST API reference](https://api.reference.langfuse.com)
- [Self-hosting guide](https://langfuse.com/self-hosting)
- [Langfuse changelog](https://langfuse.com/changelog)
- [Langfuse repository](https://github.com/langfuse/langfuse)
- [Python SDK repository and releases](https://github.com/langfuse/langfuse-python/releases)
- [Langfuse Helm chart](https://github.com/langfuse/langfuse-k8s)
- [OpenTelemetry GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)

## 🤝 Contributing

Contributions are welcome. Read the [contributing guide](https://github.com/TheLearningHubOrg/.github/blob/main/CONTRIBUTING.md) and the [code of conduct](https://github.com/TheLearningHubOrg/.github/blob/main/CODE_OF_CONDUCT.md) before you open a pull request. Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), which drive the automated changelog.

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Langfuse](https://langfuse.com) and its maintainers
- [OpenTelemetry](https://opentelemetry.io/) for the tracing foundation the SDK builds on
- [FastAPI](https://fastapi.tiangolo.com/), [Uvicorn](https://www.uvicorn.org/), [Pydantic](https://docs.pydantic.dev/), [pytest](https://docs.pytest.org/) and [Ruff](https://docs.astral.sh/ruff/), used by the starter project

## 🌐 Connect with me

- [Twitter](https://twitter.com/manthan_ank)
- [LinkedIn](https://www.linkedin.com/in/manthanank)
- [Facebook](https://www.facebook.com/manthanank/)
- [Instagram](https://www.instagram.com/manthan_ank/)
- [YouTube](https://www.youtube.com/@manthanank)
- [GitHub](https://github.com/manthanank)

## ☕ Support

If you like this learning repository and find it useful, consider buying me a coffee or sponsoring me through GitHub Sponsors. Your support helps me keep these guides up to date. Thank you!

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-donate-FFDD00?logo=buymeacoffee&logoColor=000)](https://www.buymeacoffee.com/manthanank)

[![Sponsor Me](https://img.shields.io/badge/Sponsor-GitHub-green?logo=github)](https://github.com/sponsors/manthanank)

---

Show your support by 🌟 the repository.
