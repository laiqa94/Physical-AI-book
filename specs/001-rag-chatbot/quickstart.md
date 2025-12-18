# Quickstart Guide: Integrated RAG Chatbot for a Published Technical Book

## Overview
This guide provides the essential steps to get the RAG chatbot system up and running for your technical book.

## Prerequisites
- Python 3.11+
- Docker and Docker Compose (for local development)
- Cohere API key
- Qdrant Cloud account and API key
- Neon Serverless Postgres account and connection string

## Environment Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables
Create a `.env` file in the project root:

```env
# Cohere Configuration
COHERE_API_KEY=your_cohere_api_key_here

# Qdrant Configuration
QDRANT_API_KEY=your_qdrant_api_key_here
QDRANT_URL=your_qdrant_cluster_url_here

# Database Configuration
NEON_DATABASE_URL=your_neon_postgres_connection_string_here

# Application Configuration
APP_ENV=development
SECRET_KEY=your_secret_key_here
DEBUG=true
```

## Initial Setup

### 1. Index Your Book Content
```bash
# Process Docusaurus content and create embeddings
python scripts/index_book_content.py --source-path ./docs --target-db qdrant
```

### 2. Initialize Database
```bash
# Run database migrations
python scripts/init_database.py
```

### 3. Start the Services
```bash
# Start backend API
uvicorn backend.main:app --reload --port 8000

# In another terminal, start the frontend
cd frontend
npm install
npm start
```

## API Usage

### 1. Create a Session
```bash
curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "mode": "global_book_rag"
  }'
```

### 2. Send a Message
```bash
curl -X POST http://localhost:8000/api/v1/sessions/{session_id}/messages \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "content": "What is the main concept in chapter 1?"
  }'
```

### 3. Use Selected-Text Mode
```bash
curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "mode": "selected_text_only",
    "selected_text": "The main concept is about..."
  }'
```

## Frontend Integration

### 1. Docusaurus Plugin Installation
```bash
npm install @your-org/rag-chatbot-plugin
```

### 2. Configuration in docusaurus.config.js
```js
module.exports = {
  plugins: [
    [
      '@your-org/rag-chatbot-plugin',
      {
        apiUrl: 'http://localhost:8000',
        apiKey: 'your-api-key',
      },
    ],
  ],
};
```

### 3. Component Usage
The chatbot will appear as an embedded component in your Docusaurus pages.

## Testing

### 1. Run Unit Tests
```bash
python -m pytest tests/unit/
```

### 2. Run Integration Tests
```bash
python -m pytest tests/integration/
```

### 3. Run Contract Tests
```bash
python -m pytest tests/contract/
```

## Configuration Options

### Environment Variables
- `APP_ENV`: Environment (development, staging, production)
- `DEBUG`: Enable debug mode (true/false)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `CACHE_TTL`: Cache time-to-live in seconds
- `MAX_CONTEXT_LENGTH`: Maximum context length for LLM
- `EMBEDDING_BATCH_SIZE`: Batch size for embedding operations

### API Rate Limits
- Default: 100 requests per minute per IP
- Configurable in `config/api_limits.py`

## Troubleshooting

### Common Issues

1. **API Key Errors**: Verify all API keys are correctly set in environment variables
2. **Database Connection**: Check NEON_DATABASE_URL format and network connectivity
3. **Qdrant Connection**: Verify QDRANT_URL and QDRANT_API_KEY
4. **Embedding Issues**: Check Cohere API key and rate limits

### Logging
- Backend logs: `logs/backend.log`
- Frontend logs: Browser console
- Error tracking: Integrated with your preferred error tracking service

## Next Steps
1. Customize the frontend UI to match your book's design
2. Fine-tune the RAG pipeline for your specific content
3. Implement additional analytics and monitoring
4. Set up automated content indexing for updates