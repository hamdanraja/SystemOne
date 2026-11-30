# System 1 Models for Intelligent Tool Routing | Small Language Models & AI Decision Systems

**Research and experimentation with lightweight AI decision models for intelligent tool selection, efficient agent architectures, and scalable LLM tool routing.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![AI](https://img.shields.io/badge/AI-Tool%20Routing-purple)](#)
[![Models](https://img.shields.io/badge/Models-6-green)](#models-under-investigation)
[![Tools](https://img.shields.io/badge/Dummy%20Tools-30-orange)](#tool-registry)

## Overview

What happens when an AI agent has access to hundreds or thousands of tools?

As AI agents become increasingly capable, they need to interact with external tools, APIs, databases, services, and other systems. However, providing a large collection of tool definitions to a language model creates additional context consumption, increases inference overhead, and makes tool selection more challenging.

This project explores an alternative approach:

**Can small language models (SLMs), particularly lightweight System 1 decision models, act as an intelligent routing layer that selects relevant tools before involving a larger reasoning model?**

The project investigates six lightweight model implementations using a registry of 30 dummy tools and a benchmark dataset containing single-tool, multi-tool, and complex natural-language requests.

The primary focus is intelligent tool selection, model-based decision-making, confidence estimation, and benchmarking lightweight AI models.

## The Problem: Tool Selection at Scale

Traditional LLM-based agent architectures frequently expose tool definitions directly to the main model.

Each tool may contain:

- Tool name
- Description
- Input parameters
- JSON schema
- Usage instructions
- Additional metadata

As the tool ecosystem grows, these definitions compete with the user's query, system instructions, and conversation history for context-window space.

For example, consider an environment containing:

- 50 tool providers or servers.
- 50 tools per provider.
- 2,500 total available tools.

Loading every tool definition into the main LLM can create substantial context overhead.

Potential consequences include:

1. Increased input-token consumption.
2. Higher inference costs.
3. Increased response latency.
4. Context-window pressure.
5. Incorrect tool selection.
6. Confusion between tools with similar descriptions.
7. Reduced scalability of AI agent architectures.

This project investigates whether lightweight decision models can help address the tool-selection part of this problem.

## Research Inspiration

This experiment was inspired by Anthropic's research:

**Introducing Advanced Tool Use on the Claude Developer Platform**

https://www.anthropic.com/research/advanced-tool-use

Anthropic introduces three important capabilities:

- Tool Search Tool: Dynamically discovers relevant tools instead of loading every definition upfront.
- Programmatic Tool Calling: Uses code to orchestrate tool workflows and reduce unnecessary intermediate context.
- Tool Use Examples: Improves tool invocation through concrete examples.

My experiment explores a complementary research direction: using lightweight decision models to identify relevant tools before passing selected tool definitions to a larger LLM.

This project is an independent experiment, not an implementation of Anthropic's Tool Search API.

## Core Concept: System 1 Decision Models

The architecture separates lightweight decision-making from more advanced reasoning.

### System 1: Lightweight Decision Layer

System 1 represents the fast decision-making layer in this experimental architecture.

Its responsibilities include:

- Understanding natural-language requests.
- Identifying user intent.
- Selecting relevant tools.
- Handling multi-tool requests.
- Evaluating tool-selection confidence.
- Abstaining or requesting review when selection is uncertain.

### System 2: Main Reasoning Layer

The larger reasoning model would handle tasks such as:

- Understanding complex instructions.
- Generating tool arguments.
- Executing tool workflows.
- Processing tool results.
- Generating final responses.

The current repository primarily implements and evaluates the System 1 decision layer. Full System 2 orchestration and production tool execution are future extensions.

## Models Under Investigation

Six lightweight model implementations are included.

| Model | Parameters | Implementation |
|---|---:|---|
| Laya | 421M | Laya Router |
| D3 Nano | 2.21B | D3 System One |
| D3 Lite | 853M | D3 System One |
| Bekko 400M | 395M | Bekko System One |
| Jev-Style 2B | 1.88B | Jev-Style Decision |
| Unee 2B | 1.88B | Unee System One |

These models provide different approaches to lightweight classification, judgment, and decision-making.

The experiment compares their ability to identify the appropriate tool from a shared collection of available tool descriptions.

## Tool Registry

The experimental environment contains 30 individual dummy tools implemented using Python and LangChain tool definitions.

### Available tools

**Mathematical and financial tools**
- calculate_tip
- calculate_percentage
- calculate_compound_interest
- calculate_average
- find_maximum_value
- find_minimum_value

**Unit conversion**
- convert_temperature
- convert_distance
- convert_weight

**Text and language processing**
- count_words
- detect_language
- translate_text
- sentiment_analysis
- extract_keywords
- generate_summary

**Content generation and reasoning**
- generate_poem
- generate_quiz
- explain_concept

**Validation and utilities**
- validate_email_address
- generate_username
- generate_random_number
- calculate_age
- format_timestamp
- calculate_date_difference
- find_weekday
- check_leap_year

**Geometry and health calculations**
- calculate_rectangle_area
- calculate_circle_area
- calculate_triangle_area
- calculate_bmi

All 30 tools are simulations that return mock or calculated results. They are not production integrations or MCP servers.

## Architecture

The current implementation follows a decision-only tool-routing workflow.

```text
             User Query
                  |
                  v
          Query Processing
                  |
                  v
         Multi-Request Splitting
                  |
                  v
       Lightweight Decision Model
                  |
                  v
       Compare Against 30 Tools
                  |
                  v
         Tool Selection Output
                  |
          +-------+-------+
          |               |
          v               v
     Confidence       No Match /
     Evaluation       Low Confidence
          |               |
          v               v
    Selected Tool       Review
          |
          v
    Benchmark Results
```

### Workflow

1. A user submits a natural-language request.
2. The application identifies individual actions in multi-part requests.
3. The configured decision model evaluates the request against the available tool descriptions.
4. The model selects the most appropriate tool for each request segment.
5. The application evaluates confidence and validates the selected tool.
6. Uncertain, invalid, or unmatched decisions can be sent for review.
7. Selection details and benchmark results are recorded.

Multi-request splitting currently uses a Python-based query segmentation mechanism before individual tool decisions are made.

## Benchmarking Methodology

The benchmark dataset contains 30 predefined natural-language queries.

| Category | Number of Queries | Purpose |
|---|---:|---|
| Single | 10 | Select one appropriate tool |
| Multi | 10 | Identify multiple tools across multiple actions |
| Complex | 10 | Handle requests involving several operations |
| **Total** | **30** | **Tool-selection evaluation** |

Each model is evaluated against the same expected tool selections.

### Evaluation Metrics

**1. Exact Match Accuracy**

Measures whether the selected tool set exactly matches the expected tool set.

**2. Precision**

Measures how many selected tools are relevant to the expected request.

**3. Recall**

Measures how many expected tools were successfully identified.

**4. Inference Latency**

Measures the recorded time required for the decision pipeline.

**5. Confidence Scores**

Examines the model's confidence or probability distribution across available tool choices.

**6. Unresolved Decisions**

Tracks requests for which the model abstains, selects no suitable tool, or requires further review.

## Experimental Results

The following results were calculated from the benchmark CSV files included in this repository.

| Model | Exact Matches | Accuracy | Average Latency |
|---|---:|---:|---:|
| Laya | 25/30 | 83.3% | 4.584 s |
| D3 Nano | 30/30 | 100% | 97.027 s |
| D3 Lite | 30/30 | 100% | 35.358 s |
| Bekko 400M | 30/30 | 100% | 10.022 s |
| Jev-Style 2B | 30/30 | 100% | 38.937 s |
| Unee 2B | 30/30 | 100% | 19.519 s |

### Initial Observations

- Five model implementations achieved 100% exact-match accuracy on the predefined benchmark.
- Laya achieved 83.3% exact-match accuracy.
- Bekko 400M demonstrated the lowest average latency among the five implementations with 100% exact matches.
- Laya recorded the lowest overall average latency, with lower accuracy.
- Different model backends demonstrated different latency and confidence characteristics.

These are initial experimental observations, not evidence of generalization to unseen tools or real-world MCP environments.

Latency comparisons should also be interpreted in the context of the respective model runtimes, hardware, and execution configurations.

## Technologies and Libraries

- Python
- LangChain Core
- Streamlit
- PyTorch
- Hugging Face Transformers
- Laya
- System One model interfaces
- Unee
- Jev-Style
- Pandas
- OpenPyXL
- CSV and Excel benchmarking

## Project Structure

```text
small-llm-intelligent-tool-routing/
│
├── bekko_400m_tool_router/
│   ├── app.py
│   ├── config.py
│   ├── decision_backends.py
│   ├── dummy_tools.py
│   ├── selector.py
│   ├── orchestrator.py
│   ├── evaluate.py
│   ├── token_tracker.py
│   ├── export_excel.py
│   └── tests/
│
├── d3_lite_tool_router/
│
├── d3_nano/
│
├── jev_style_2b_tool_router/
│
├── laya_qwen_tool_router/
│
├── unee_2b_tool_router/
│
└── README.md
```

Each model implementation has its own configuration, decision backend or selector, tool registry, evaluation scripts, and benchmark reports.

## Running an Experiment

Each model has its own requirements and runtime configuration.

General workflow:

```bash
cd bekko_400m_tool_router

python -m venv .venv

pip install -r requirements.txt
```

Configure the required model backend and dependencies using the project's `.env.example` and model-specific instructions.

Run the benchmark:

```bash
python evaluate.py
```

Launch the interactive Streamlit interface:

```bash
streamlit run app.py
```

The interface allows users to submit requests, inspect selected tools, examine confidence distributions, and review decision details.

Consult each model directory for its specific installation and model-serving requirements.

## Current Implementation vs Future Scope

### Implemented

- Six separate model-specific project implementations.
- 30 registered dummy tools.
- Single-tool selection.
- Multi-tool request segmentation.
- Complex natural-language query evaluation.
- Model-specific decision backends.
- Tool-selection confidence handling.
- Low-confidence and unresolved decision handling.
- Streamlit interfaces.
- CSV benchmark generation.
- Excel benchmark exports.
- Unit tests for important components.

### Future Research

- Expand the tool registry to 100, 500, and 2,500+ tools.
- Evaluate models on unseen tools and queries.
- Compare System 1 decision models against BM25 retrieval.
- Compare decision models against embedding-based semantic search.
- Introduce hierarchical tool discovery.
- Develop confidence-based routing and model fallback.
- Integrate System 1 routing with System 2 reasoning models.
- Implement actual tool execution and parameter generation.
- Extend the architecture to Model Context Protocol (MCP).
- Measure input-token savings against a controlled baseline.
- Evaluate accuracy, latency, throughput, and cost at larger scales.

## Research Limitations

This project is an experimental prototype.

- The benchmark currently contains 30 predefined queries.
- All registered tools are dummy tools.
- The applications focus on tool selection rather than production tool execution.
- No MCP server integration is currently implemented.
- The benchmark does not establish generalization to arbitrary tools.
- Token reduction has not yet been measured through a controlled before-and-after experiment.
- Results may vary with model versions, hardware, quantization, and runtime configurations.

## Research Question

Can lightweight System 1 decision models efficiently identify relevant tools in large AI agent environments, reducing the number of unnecessary tool definitions that need to be exposed to a larger reasoning model while maintaining reliable selection accuracy?

This project provides an initial experimental foundation for investigating that question.

## References

1. Anthropic – Introducing Advanced Tool Use on the Claude Developer Platform (2025).  
   https://www.anthropic.com/research/advanced-tool-use

2. LangChain Documentation.  
   https://python.langchain.com/

3. Hugging Face Transformers Documentation.  
   https://huggingface.co/docs/transformers

## Keywords

System 1 Models, System One AI, Small Language Models, SLMs, Lightweight Language Models, AI Decision Models, Decision-Making Models, Intelligent Tool Routing, LLM Tool Selection, AI Tool Selection, Tool Discovery, Tool Classification, Tool Routing Architecture, AI Agent Architecture, Agentic AI, AI Agents, LLM Agents, Context Window Optimization, Token Efficiency, Token Optimization, Efficient LLM Inference, Model-Based Routing, Semantic Tool Discovery, Multi-Tool Selection, Natural Language Classification, Confidence-Based Routing, LangChain Tools, LangGraph, Model Context Protocol, MCP, Advanced Tool Use, AI Research, Small AI Models, Python AI Projects, LLM Benchmarking, AI Model Evaluation.
