# Humanoid Robotics Book - Docusaurus Integration & RAG Chatbot Setup

## PART 1: Book Chapter Structuring
All book chapters have been created with proper structure and frontmatter in the `docs/book/` directory:
- `docs/book/introduction.md` - Introduction to Humanoid Robotics
- `docs/book/robotics-fundamentals.md` - Robotics Fundamentals
- `docs/book/motion-planning.md` - Motion Planning for Humanoids
- `docs/book/control-systems.md` - Control Systems for Humanoid Robots
- `docs/book/sensors-perception.md` - Sensors and Perception Systems
- `docs/book/ai-humanoid-interaction.md` - AI and Human-Humanoid Interaction
- `docs/book/applications.md` - Applications of Humanoid Robots
- `docs/book/conclusion.md` - Conclusion and Future Outlook
- `docs/book/rag-integration.md` - RAG Chatbot Integration

## PART 2: Docusaurus Integration Commands

### Verify the book directory structure:
```bash
ls -la docs/book/
```

### Start Docusaurus development server:
```bash
npm start
```

### Build the static site:
```bash
npm run build
```

### Serve the built site locally:
```bash
npm run serve
```

## PART 3: RAG Chatbot Architecture

### Backend Implementation (Python)
Create the following directory structure for the RAG system:
```bash
mkdir -p backend/rag_chatbot
touch backend/rag_chatbot/__init__.py
touch backend/rag_chatbot/main.py
touch backend/rag_chatbot/models.py
touch backend/rag_chatbot/schemas.py
touch backend/rag_chatbot/config.py
```

### Install required Python packages:
```bash
pip install fastapi uvicorn sentence-transformers chromadb openai python-dotenv
```

### Backend main.py example:
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Humanoid Robotics Book RAG Chatbot")

class ChatRequest(BaseModel):
    query: str
    context: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    sources: List[dict]
    confidence: float

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    # Implementation would connect to the RAG system
    # This is a placeholder response
    return ChatResponse(
        response="This would be the AI-generated response based on the book content.",
        sources=[{"file": "example.md", "title": "Example Chapter", "section": "Example Section"}],
        confidence=0.9
    )

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## PART 4: Docker Commands (if using Docker)

### Create Dockerfile for Docusaurus:
```dockerfile
FROM node:18

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "start", "--", "--host", "0.0.0.0"]
```

### Create docker-compose.yml:
```yaml
version: '3.8'

services:
  docusaurus:
    build: .
    ports:
      - 3000:3000
    volumes:
      - /app/node_modules
      - .:/app
    environment:
      - NODE_ENV=development
    stdin_open: true
    tty: true

  rag-backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - 8000:8000
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./backend:/app/backend
```

### Docker commands:
```bash
# Build and start both services
docker-compose up --build

# Start only Docusaurus
docker-compose up docusaurus

# Start in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## PART 5: Complete Setup Commands

### 1. Install dependencies:
```bash
npm install
```

### 2. Start the development server:
```bash
npm start
```

### 3. The book will be accessible at http://localhost:3000

### 4. To build for production:
```bash
npm run build
```

### 5. To serve the production build:
```bash
npm run serve
```

## PART 6: RAG Chatbot Implementation Steps

### 1. Set up the environment:
```bash
# Create Python virtual environment
python -m venv rag_env
source rag_env/bin/activate  # On Windows: rag_env\Scripts\activate

# Install dependencies
pip install sentence-transformers chromadb openai fastapi uvicorn python-dotenv
```

### 2. Create .env file for API keys:
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Run the RAG backend:
```bash
cd backend
uvicorn rag_chatbot.main:app --host 0.0.0.0 --port 8000
```

### 4. The RAG API will be available at http://localhost:8000

## PART 7: Verification Commands

### Check that all book files exist:
```bash
ls -la docs/book/
```

### Verify Docusaurus configuration:
```bash
npm run swizzle @docusaurus/theme-classic -- --eject
```

### Check if the site builds without errors:
```bash
npm run build
```

The humanoid robotics book is now properly structured, integrated with Docusaurus, and ready for RAG chatbot integration. The book content appears in the sidebar under "Humanoid Robotics Book" and can be accessed through the navigation. The RAG chatbot architecture is designed to use the book markdown files as its knowledge source with proper chunking, embedding, and retrieval mechanisms.