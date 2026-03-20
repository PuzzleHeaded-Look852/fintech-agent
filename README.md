# Autonomous FinTech Reconciliation Agent

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_AI-red?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.1-black?style=for-the-badge)
![Pandas](https://img.shields.io/badge/Pandas-Data_Processing-150458?style=for-the-badge&logo=pandas)

An autonomous, multi-agent AI workflow designed to solve complex B2B SaaS billing reconciliation. This system utilizes a ReAct (Reason + Act) loop to intelligently parse unstructured banking data, perform semantic entity matching, and execute secure database updates without human intervention.

## The Business Problem Solved

In enterprise SaaS, matching messy bank wire transfers (unstructured CSV/PDF data) to clean internal invoices (structured SQL/JSON data) is a massive manual bottleneck. 

This agent automates the back office. It dynamically reads the banking ledger, uses an LLM to logically deduce that a payment from "ACME GMBH" corresponds to an invoice for "Acme Corporation," calculates short payments, and securely executes Python tools to update the internal database in real time.

## System Architecture & Features

* **Agentic Orchestration:** Built with `LangGraph` to create an autonomous reasoning loop, moving beyond simple chat interfaces into action-oriented AI execution.
* **Deterministic Tool Calling:** The LLM is bound to strictly typed Python functions, allowing it to manipulate Pandas DataFrames and JSON databases.
* **Thread-Safe Data Operations:** Implements `threading.Lock()` to prevent database corruption during parallel execution of asynchronous AI tool calls.
* **Hallucination Mitigation:** Utilizes strict prompt engineering guardrails to prevent unauthorized database modifications on unmatched financial records.

## Local Setup & Installation

**1. Clone the repository**
```bash
git clone [https://github.com/YourUsername/fintech-agent.git](https://github.com/YourUsername/fintech-agent.git)
cd fintech-agent