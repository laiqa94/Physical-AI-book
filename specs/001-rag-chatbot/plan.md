# Implementation Plan: Integrated RAG Chatbot for a Published Technical Book

**Branch**: `001-rag-chatbot` | **Date**: 2025-12-16 | **Spec**: [link]
**Input**: Feature specification from `/specs/001-rag-chatbot/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a dual-mode RAG chatbot system that allows users to ask questions about book content with strict grounding requirements. The system supports both full-book retrieval mode using vector search and selected-text-only mode with strict context isolation, ensuring zero hallucinations and deterministic responses.

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.11
**Primary Dependencies**: FastAPI, Cohere SDK, Qdrant Client, SQLAlchemy, Pydantic, Docusaurus, ChatKit
**Storage**: Neon Serverless Postgres (SQL - sessions, chat history), Qdrant Cloud (Vector - book content embeddings)
**Testing**: pytest, contract testing for API endpoints
**Target Platform**: Linux server (cloud deployment) with Docusaurus frontend
**Project Type**: web
**Performance Goals**: <10 second response time for 95% of requests, support concurrent users
**Constraints**: Zero hallucinations, strict context isolation between modes (Global Book RAG vs Selected-Text-Only), deterministic responses, no external knowledge beyond book content
**Scale/Scope**: Single tenant book application, multiple concurrent users, support for large book content with efficient retrieval

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Based on the constitution, the implementation must satisfy these requirements:

1. **Grounded Accuracy**: Every answer must be strictly based on provided or retrieved book content. No hallucinations, assumptions, or external knowledge are permitted. Implementation will validate all responses against source material.

2. **Context Obedience**: The system must respect context boundaries, especially in selected-text-only mode. The implementation will enforce strict mode isolation with separate processing paths.

3. **Deterministic Behavior**: Given the same inputs and context, the system should produce consistent outputs. Implementation will ensure reproducible responses through consistent processing order and state management.

4. **Transparency**: If the answer is not present in the available context, the system must say so clearly. Implementation will include explicit response validation and refusal mechanisms.

5. **Global Book RAG Mode**: Implementation must utilize Cohere embeddings and Qdrant Cloud for efficient retrieval. Answers must be derived exclusively from retrieved chunks without incorporating external knowledge.

6. **Selected Text Only Mode**: Implementation must use only user-selected text as context with vector database retrieval disabled in this mode. The system must respond with "The selected text does not contain enough information to answer this question" when insufficient information exists.

7. **Cohere API Integration**: Implementation must exclusively use Cohere APIs as the language model and embedding provider for all generation and embedding operations.

## Project Structure

### Documentation (this feature)

```text
specs/001-rag-chatbot/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   ├── services/
│   ├── api/
│   └── config/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/
```

**Structure Decision**: Web application structure with separate backend (FastAPI) and frontend (Docusaurus with ChatKit) to support the RAG system requirements.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |