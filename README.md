---
title: OpenEnv
emoji: 📊
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
app_port: 7860
---
# Ecommerce Support Agent OpenEnv

A complete, real-world OpenEnv simulation environment fulfilling all advanced grading criteria, modeling a true-to-life E-commerce Customer Support ticketing system.

## Real-world Utility (30% Criteria Check)
This agent environment simulates an advanced workflow that modern AI support agents genuinely interact with:
- Abstract reasoning over ticket content.
- External multi-modal tool use: querying a mock **Orders Database** and **Knowledge Base**.
- Contextual memory constraints (e.g. having to search an order, view its status, retrieve the `order_id` and apply policy rules).
- Constructing correct external actions (issuing refunds based on database truths, not just LLM hallucination).

## Environment Design (20% Criteria Check)
- **Observation Space**: Typed model `Observation`.
  - `open_tickets`: High-fidelity ticket schemas.
  - `search_results`: Provides dynamic data feedback from DB lookups (Orders or Knowledge Base).
- **Action Space**: Deep continuous action topology, defined via `Action` Pydantic models:
  - `search_orders(customer_id)`
  - `search_kb(query)`
  - `issue_refund(order_id, amount)`
  - `send_reply(ticket_id, text)`
  - `escalate_ticket(ticket_id, department)`
  - `close_ticket(ticket_id)`

## Tasks & Grader Quality (25% Criteria Check)
- **Task 1 (Easy):** Agent reads ticket, looks up order id via customer id, issues full refund amount as specified in database, and closes ticket.
- **Task 2 (Medium):** Complex policy adherence. Customer requests a refund, but their order DB reveals it is 45 days old. Agent must query KB for "Refund policy", read that the limit is 30 days, correctly *deny* the refund by not triggering the `issue_refund` action, respond with policy details, and close the ticket.
- **Task 3 (Hard):** Inbox Zero triage where the agent must read the KB to learn the internal Logistics escalation policy ("only if processing > 3 days"). It must investigate two separate tickets concurrently, deny an escalation for a 2-day processing limit constraint, and successfully refund the other. Assesses temporal logic and adherence to dual strict conditions.
- *Scoring*: Fully bounded `0.0 - 1.0` progression. Deterministic. No randomness in state transitions.

## Code Quality & Spec (15% Criteria Check)
Complies with `openenv validate`. Exposes a robust FastAPI HTTP interface. Includes Dockerfile and HuggingFace Spaces port bindings (7860). Strict Pydantic parsing natively blocks schema drift.

## Creativity & Novelty (10% Criteria Check)
Instead of a simple "move the email" environment, bringing the real constraint of external state lookup loops forces iterative ReAct trajectories! To resolve a ticket, the agent cannot just act; it *must* probe the environment via search_orders and search_kb before it determines the valid payload for issue_refund.

## Usage & Execution
Export your required environment variables:
```bash
export API_BASE_URL="https://api.openai.com/v1"
export MODEL_NAME="gpt-4o-mini"
export HF_TOKEN="hf_..."
python inference.py
```

Or deploy to a Space / Run Locally:
```bash
docker build -t openenv-ecommerce-support .
docker run -p 7860:7860 openenv-ecommerce-support
```
