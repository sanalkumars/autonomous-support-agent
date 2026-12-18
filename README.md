# Autonomous Customer Support Agent

An AI-powered customer support automation platform that investigates customer issues, gathers relevant information, recommends or performs approved actions, and keeps a human in control of sensitive decisions.

> **Project status:** In development. This repository documents the target architecture and implementation plan. Features are introduced incrementally across the project phases; not every component described below is implemented yet.

---

## 1. The Problem

Customer support teams often handle repetitive, multi-step requests such as:

- *"My order has not arrived. Can you check its status?"*
- *"The product arrived damaged. What are my options?"*
- *"I want to return my order and request a refund."*
- *"Can you explain the refund or replacement policy?"*

A conventional chatbot may answer questions, but it often cannot reliably complete the operational workflow. A support employee may need to identify the customer, look up an order, check shipping events, find the correct policy, decide what action is allowed, request approval, and then verify the outcome.

This creates several challenges:

1. **Fragmented information:** Customer, order, shipping, and policy information may live in different systems.
2. **Manual investigation:** Support employees repeat the same lookup steps for common issues.
3. **Inconsistent decisions:** Responses and actions may vary between support employees.
4. **Limited automation:** A chatbot that only generates text cannot safely complete business operations.
5. **Risk of unauthorized actions:** Actions such as refunds must follow business rules and approval requirements.
6. **Poor traceability:** Teams need to know what information the system used and which actions it performed.

---

## 2. What We Are Building

We are building an **autonomous, tool-using customer support agent** using Python, FastAPI, and LangGraph.

The system receives a customer support ticket and works through a controlled workflow. It classifies the issue, gathers the required context using tools, retrieves relevant company policies, determines the next appropriate step, and prepares a response.

When an action is sensitive—such as issuing a refund—the workflow pauses and requests human approval. After approval, the system executes the action through a controlled tool and verifies the result before responding.

The first version uses **mock order, shipping, and refund services**. This allows us to build and test the agent safely without connecting to a real commerce platform or moving real money.

### Example Scenario

A customer submits:

> *"I ordered a laptop five days ago, but it hasn't arrived. Can you check what's happening? If it is delayed, I would like a refund."*

The agent should:

1. Classify the request as an order-delivery issue with a possible refund request.
2. Identify the customer and locate the relevant order.
3. Retrieve order information.
4. Check the shipment status.
5. Retrieve the applicable delivery and refund policies.
6. Decide whether the order meets the conditions for a refund.
7. If a refund is appropriate, pause and request human approval.
8. Execute the approved refund through the mock refund service.
9. Verify the action result.
10. Provide the customer with a clear response and retain an audit trail.

The agent must not invent an order status, claim that a refund was issued when it was not, or bypass the approval requirement.

---

## 3. Project Goals

- Build a practical agentic AI application rather than a question-answering chatbot.
- Use LangGraph to model a stateful, multi-step workflow.
- Give the agent access to controlled tools for order lookup, shipping checks, policy retrieval, and refund processing.
- Use retrieval-augmented generation (RAG) to ground policy-related decisions in company documents.
- Persist ticket data and agent execution state.
- Support human-in-the-loop approval for sensitive actions.
- Validate tool inputs and outputs with Pydantic.
- Add automated tests, structured logging, and failure handling.
- Package and deploy the application using Docker and AWS-oriented CI/CD.

---

## 4. High-Level Architecture

The following diagram shows the planned components and how requests move through the system.

![Autonomous Customer Support Agent architecture](docs/architecture.png)

### Component Responsibilities

| Component | Responsibility |
| :--- | :--- |
| **Jinja2 + HTMX** | Server-rendered support dashboard and interactive ticket views |
| **FastAPI** | HTTP endpoints, request validation, application services, and API orchestration |
| **LangGraph** | Agent workflow, state transitions, conditional routing, checkpoints, and pause/resume |
| **AWS Bedrock** | Primary LLM provider for classification, reasoning, and response generation |
| **PostgreSQL** | Persistent customer, ticket, message, action, and audit data |
| **Redis** | Caching and short-lived coordination where appropriate |
| **Pinecone** | Vector search for relevant company policies and support knowledge |
| **SQLAlchemy + asyncpg** | Python database access using asynchronous PostgreSQL connections |
| **Pydantic** | Input/output schemas and configuration validation |
| **Docker** | Reproducible application packaging |
| **GitHub Actions** | Automated quality checks and deployment pipeline |
| **AWS ECR + EC2** | Container image registry and initial application hosting |

> **Important:** LangGraph state persistence is a separate concern from ordinary ticket storage. PostgreSQL stores business records; a LangGraph checkpointer stores workflow state so an interrupted workflow can resume, including after a human approval pause.

---

## 5. End-to-End Agent Workflow

```mermaid
flowchart TD
    A[Customer submits ticket] --> B[FastAPI validates request]
    B --> C[Create ticket and initial state]
    C --> D[Classify issue with LLM]
    D --> E[Identify customer and relevant order]
    E --> F[Call order lookup tool]
    F --> G[Check shipping status]
    G --> H[Retrieve relevant policies from Pinecone]
    H --> I[Evaluate facts against policy]
    I --> J{Is an action required?}
    J -->|No| N[Generate grounded response]
    J -->|Yes| K{Is action sensitive?}
    K -->|No| L[Execute permitted tool]
    K -->|Yes| M[Pause for human approval]
    M -->|Rejected| N
    M -->|Approved| L
    L --> O[Verify tool result]
    O --> N
    N --> P[Save response and audit trail]
    P --> Q[Show response in support dashboard]


    ## Running app by
     uv run uvicorn app.main:app --reload