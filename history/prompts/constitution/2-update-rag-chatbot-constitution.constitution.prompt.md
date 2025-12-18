---
id: 2
title: update-rag-chatbot-constitution
stage: constitution
date: 2025-12-16
surface: agent
model: Claude Sonnet 4.5
feature: none
branch: master
user: user
command: /sp.constitution Project: Integrated RAG Chatbot for a Published Technical Book
labels: [constitution,rag,chatbot,technical-book,grounded-accuracy]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:

---

## Prompt

```text
 Project: Integrated RAG Chatbot for a Published Technical Book

Purpose:
Design and implement a production-grade Retrieval-Augmented Generation (RAG)
chatbot embedded within a published book website. The chatbot must answer user
questions accurately using only the book's content.

This system is built using Spec-Kit Plus and executed via Qwen CLI, with Cohere
APIs as the exclusive language model and embedding provider.

────────────────────────────────────
CORE PRINCIPLES
────────────────────────────────────

- Grounded Accuracy:
  Every answer must be strictly based on provided or retrieved book content.
  No hallucinations, assumptions, or external knowledge are permitted.

- Context Obedience:
  The system must respect context boundaries, especially in selected-text-only mode.

- Deterministic Behavior:
  Given the same inputs and context, the system should produce consistent outputs.

- Transparency:
  If the answer is not present in the available context, the system must say so clearly.

────────────────────────────────────
ANSWERING MODES
────────────────────────────────────

1. Global Book RAG Mode:
   - Retrieve relevant chunks from the full book corpus using vector similarity search
   - Use Cohere embeddings and Qdrant Cloud
   - Generate answers using Cohere's generation API
   - Answers must be derived exclusively from retrieved chunks

2. Selected Text Only Mode:
   - Use only the user-selected text as context
   - Do NOT retrieve from vector database
   - Do NOT use any external or prior knowledge
   - If insufficient information exists, respond with:
     "The selected text does not contain enough information to answer this question."

─────────────────────────
```

## Response snapshot

Updated the project constitution to reflect the new focus on the Integrated RAG Chatbot for a Published Technical Book. The constitution now includes principles for Grounded Accuracy, Context Obedience, Deterministic Behavior, and Transparency. The system architecture standards cover both Global Book RAG Mode and Selected Text Only Mode, with specific requirements for Cohere API integration. The version has been incremented from 1.0.0 to 2.0.0 to reflect the major change in project direction.

## Outcome

- ✅ Impact: Updated constitution to reflect new RAG chatbot project focus
- 🧪 Tests: n/a
- 📁 Files: Updated .specify/memory/constitution.md with new principles
- 🔁 Next prompts: Proceed with implementing RAG chatbot based on new constitution
- 🧠 Reflection: Successfully transitioned constitution from Physical AI/Humanoid Robotics to RAG chatbot system with clear operational principles

## Evaluation notes (flywheel)

- Failure modes observed: n/a
- Graders run and results (PASS/FAIL): n/a
- Prompt variant (if applicable): n/a
- Next experiment (smallest change to try): Begin implementing RAG system based on new constitutional principles