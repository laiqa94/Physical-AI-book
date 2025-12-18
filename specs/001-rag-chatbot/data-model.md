# Data Model: Integrated RAG Chatbot for a Published Technical Book

## Entity: Book Content

**Description**: Represents the technical book's material, including text, structure, and metadata from Docusaurus

**Fields**:
- `id` (UUID): Unique identifier for the content chunk
- `title` (String): Title of the content section
- `content` (Text): The actual text content of the book
- `source_path` (String): Path in the Docusaurus structure
- `embedding_vector` (Vector): Cohere-generated embedding vector for similarity search
- `metadata` (JSON): Additional metadata (authors, tags, hierarchy info)
- `created_at` (DateTime): Timestamp when content was indexed
- `updated_at` (DateTime): Timestamp when content was last updated

**Relationships**:
- One-to-many with Chat Session (via retrieved chunks)

## Entity: Chat Session

**Description**: Represents a user's conversation with the chatbot, including history and context

**Fields**:
- `id` (UUID): Unique identifier for the session
- `user_id` (UUID, optional): Identifier for authenticated user (if implemented)
- `session_token` (String): Anonymous session identifier
- `mode` (Enum): "global_book_rag" or "selected_text_only"
- `selected_text` (Text, optional): Text selected by user in selected-text mode
- `created_at` (DateTime): Session creation timestamp
- `updated_at` (DateTime): Last activity timestamp
- `is_active` (Boolean): Whether the session is currently active

**Relationships**:
- One-to-many with Message History
- Many-to-one with Book Content (for retrieved chunks)

## Entity: Message History

**Description**: Represents individual messages in a conversation

**Fields**:
- `id` (UUID): Unique identifier for the message
- `session_id` (UUID): Reference to the chat session
- `role` (Enum): "user" or "assistant"
- `content` (Text): The message content
- `context_used` (JSON): Information about what context was used for this response
- `source_chunks` (JSON): IDs of book content chunks used (for global mode)
- `timestamp` (DateTime): When the message was created
- `confidence_score` (Float, optional): Confidence in the response (0.0-1.0)

**Relationships**:
- Many-to-one with Chat Session
- Many-to-many with Book Content (for retrieved chunks)

## Entity: Embeddings

**Description**: Represents vector representations of book content for semantic search

**Fields**:
- `id` (UUID): Unique identifier for the embedding record
- `content_id` (UUID): Reference to the associated book content
- `vector_data` (Vector): The actual embedding vector
- `model_version` (String): Version of the embedding model used
- `created_at` (DateTime): When the embedding was generated
- `metadata` (JSON): Additional embedding metadata

**Relationships**:
- One-to-one with Book Content

## Validation Rules

### Book Content Validation
- Content must not be empty
- Source path must be valid Docusaurus path
- Embedding vector must be properly formatted
- Metadata must include required fields (title, section hierarchy)

### Chat Session Validation
- Mode must be one of the allowed values
- In selected-text mode, selected_text must be provided
- Session must be active to add new messages

### Message History Validation
- Role must be either "user" or "assistant"
- Content must not exceed LLM context limits
- Session must exist and be active
- Confidence score must be between 0.0 and 1.0 if provided

## State Transitions

### Chat Session States
1. **Created**: New session initialized
2. **Active**: User is actively chatting
3. **Inactive**: Session has timed out or been closed
4. **Archived**: Session data preserved but not actively used

### Message States
1. **Pending**: Message sent, waiting for processing
2. **Processing**: System is generating response
3. **Completed**: Response generated and returned
4. **Failed**: Error occurred during processing