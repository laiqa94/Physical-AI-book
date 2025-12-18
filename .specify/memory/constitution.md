<!-- SYNC IMPACT REPORT
Version change: 1.0.0 -> 2.0.0
Modified principles: Physical AI & Humanoid Robotics -> Integrated RAG Chatbot for Technical Book
Added sections: Grounded Accuracy, Context Obedience, Deterministic Behavior, Transparency, Answering Modes
Removed sections: Old Physical AI & Humanoid Robotics principles
Templates requiring updates:
- ✅ .specify/templates/plan-template.md - updated
- ✅ .specify/templates/spec-template.md - updated
- ✅ .specify/templates/tasks-template.md - updated
- ✅ .specify/templates/commands/*.md - reviewed
- ⚠ README.md - needs update if exists
Follow-up TODOs: Update README.md to reflect new project focus
-->

# Integrated RAG Chatbot for a Published Technical Book Constitution

## Core Principles

### Grounded Accuracy
Every answer must be strictly based on provided or retrieved book content. No hallucinations, assumptions, or external knowledge are permitted. The system must only use information that can be traced back to the source material, ensuring all responses are factually accurate and attributable to the book's content.

### Context Obedience
The system must respect context boundaries, especially in selected-text-only mode. When operating in specific modes, the chatbot must strictly adhere to the constraints of the current context without expanding beyond the permitted information scope.

### Deterministic Behavior
Given the same inputs and context, the system should produce consistent outputs. Responses must be reproducible and predictable, ensuring reliability across multiple interactions with identical parameters.

### Transparency
If the answer is not present in the available context, the system must say so clearly. The chatbot must explicitly acknowledge when information is not available in the source material rather than attempting to fabricate or infer responses.

## System Architecture Standards

### Global Book RAG Mode
The system must retrieve relevant chunks from the full book corpus using vector similarity search. Implementation must utilize Cohere embeddings and Qdrant Cloud for efficient retrieval. Answers must be derived exclusively from retrieved chunks without incorporating external knowledge.

### Selected Text Only Mode
The system must use only the user-selected text as context. Vector database retrieval must be disabled in this mode. External or prior knowledge must not be utilized. If insufficient information exists, the system must respond with: "The selected text does not contain enough information to answer this question."

### Cohere API Integration
The system must exclusively use Cohere APIs as the language model and embedding provider. All generation and embedding operations must leverage Cohere's services to maintain consistency and compatibility across the system.

## Quality Assurance Measures

### Accuracy Validation
All generated responses must be validated against the source content to ensure they are properly grounded in the book material. Automated checks must verify that answers can be traced back to specific sections of the book content.

### Context Boundary Enforcement
The system must implement strict controls to prevent information leakage between different context modes. Validation mechanisms must ensure that selected-text-only mode never accesses the broader corpus.

### Response Consistency Testing
Regular testing must be performed to verify deterministic behavior. Identical queries with identical context must produce identical or substantially similar responses across multiple executions.

## Development Workflow

### Content Integration Process
Book content must be processed and indexed following established procedures to ensure proper integration with the RAG system. Content updates must trigger appropriate re-indexing to maintain accuracy.

### API Integration Standards
All Cohere API integrations must follow best practices for authentication, rate limiting, and error handling. Fallback mechanisms must be implemented to handle API failures gracefully.

### Version Control and Maintenance
System changes must follow proper Git workflows with descriptive commit messages. Major revisions affecting the RAG pipeline must include impact assessments. The system must be regularly updated to reflect changes in book content and incorporate user feedback.

## Governance

All system development and modification must comply with these constitutional principles. Deviations require explicit justification and approval from the technical steering committee. Code reviewers must verify constitutional compliance during all review cycles. Updates to this constitution require consensus from the core development team and must maintain backward compatibility where possible. The system must undergo regular audits to ensure continued adherence to grounded accuracy and context obedience principles.

**Version**: 2.0.0 | **Ratified**: 2025-12-16 | **Last Amended**: 2025-12-16