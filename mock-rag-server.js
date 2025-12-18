const express = require('express');
const cors = require('cors');
const app = express();
const port = 8000;

app.use(cors());
app.use(express.json());

// In-memory storage for sessions and messages
let sessions = new Map();
let messages = new Map();

// Generate a random ID
function generateId() {
  return Date.now().toString() + Math.random().toString(36).substr(2, 9);
}

// Sample responses for the chatbot
const sampleResponses = [
  {
    response: "Humanoid robotics is a branch of robotics that focuses on creating robots with human-like characteristics and behaviors. These robots typically have a torso, head, two arms, and two legs, and are designed to interact with human environments.",
    sources: [{ title: "Introduction to Humanoid Robotics", file: "chapter1.pdf" }],
    confidence_score: 0.95,
    timestamp: new Date().toISOString()
  },
  {
    response: "Motion planning for robots involves determining a sequence of movements that will take the robot from its current state to a desired goal state while avoiding obstacles. This is crucial for humanoid robots to navigate complex environments.",
    sources: [{ title: "Motion Planning Algorithms", file: "chapter3.pdf" }],
    confidence_score: 0.92,
    timestamp: new Date().toISOString()
  },
  {
    response: "AI helps robots interact through computer vision, natural language processing, and machine learning algorithms. These technologies enable robots to perceive their environment, understand human commands, and respond appropriately.",
    sources: [{ title: "AI in Robotics", file: "chapter5.pdf" }],
    confidence_score: 0.94,
    timestamp: new Date().toISOString()
  },
  {
    response: "Embodied intelligence refers to the idea that intelligence emerges from the interaction between an agent and its physical environment. For humanoid robots, this means their physical form and sensors contribute to their cognitive abilities.",
    sources: [{ title: "Embodied Cognition", file: "chapter2.pdf" }],
    confidence_score: 0.91,
    timestamp: new Date().toISOString()
  },
  {
    response: "The main challenges in humanoid robotics include maintaining balance, achieving natural movement, processing sensory information in real-time, and creating intuitive human-robot interfaces.",
    sources: [{ title: "Challenges in Humanoid Robotics", file: "chapter4.pdf" }],
    confidence_score: 0.93,
    timestamp: new Date().toISOString()
  }
];

// Create a new session
app.post('/api/sessions/', (req, res) => {
  const sessionId = generateId();
  const { mode } = req.body;

  sessions.set(sessionId, {
    id: sessionId,
    mode: mode || 'global_book_rag',
    created_at: new Date().toISOString()
  });

  console.log(`Created new session: ${sessionId}`);

  res.json({
    session_id: sessionId,
    mode: mode || 'global_book_rag',
    created_at: new Date().toISOString()
  });
});

// Send a message to the chatbot
app.post('/api/messages/:sessionId', (req, res) => {
  const { sessionId } = req.params;
  const { content, context_validation_only } = req.body;

  if (!sessions.has(sessionId)) {
    return res.status(404).json({ detail: "Session not found" });
  }

  // Store the user message
  const userMessageId = generateId();
  const userMessage = {
    id: userMessageId,
    content: content,
    role: 'user',
    timestamp: new Date().toISOString(),
    session_id: sessionId
  };

  if (!messages.has(sessionId)) {
    messages.set(sessionId, []);
  }
  messages.get(sessionId).push(userMessage);

  // Select a relevant response based on the user's question
  let response;
  if (content.toLowerCase().includes('humanoid') || content.toLowerCase().includes('robot')) {
    response = sampleResponses[0];
  } else if (content.toLowerCase().includes('motion') || content.toLowerCase().includes('planning')) {
    response = sampleResponses[1];
  } else if (content.toLowerCase().includes('ai') || content.toLowerCase().includes('interact')) {
    response = sampleResponses[2];
  } else if (content.toLowerCase().includes('embodied') || content.toLowerCase().includes('intelligence')) {
    response = sampleResponses[3];
  } else if (content.toLowerCase().includes('challenge') || content.toLowerCase().includes('problem')) {
    response = sampleResponses[4];
  } else {
    // Random response if no specific match
    response = sampleResponses[Math.floor(Math.random() * sampleResponses.length)];
  }

  // Create bot response
  const botMessageId = generateId();
  const botMessage = {
    message_id: botMessageId,
    ...response,
    content: response.response
  };

  // Store the bot message
  messages.get(sessionId).push({
    id: botMessageId,
    content: response.response,
    role: 'assistant',
    sources: response.sources,
    confidence_score: response.confidence_score,
    timestamp: response.timestamp,
    session_id: sessionId
  });

  console.log(`Message processed for session ${sessionId}: ${content}`);

  res.json({
    message_id: botMessageId,
    response: response.response,
    sources: response.sources,
    confidence_score: response.confidence_score,
    timestamp: response.timestamp
  });
});

// Get all messages for a session (optional endpoint)
app.get('/api/messages/:sessionId', (req, res) => {
  const { sessionId } = req.params;

  if (!sessions.has(sessionId)) {
    return res.status(404).json({ detail: "Session not found" });
  }

  const sessionMessages = messages.get(sessionId) || [];

  res.json({
    session_id: sessionId,
    messages: sessionMessages
  });
});

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

app.listen(port, () => {
  console.log(`Mock RAG API server running at http://localhost:${port}`);
  console.log('Available endpoints:');
  console.log('  POST /api/sessions/ - Create a new session');
  console.log('  POST /api/messages/:sessionId - Send a message');
  console.log('  GET /api/messages/:sessionId - Get all messages for a session');
  console.log('  GET /health - Health check');
});