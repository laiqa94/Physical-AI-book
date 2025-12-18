import React, { useState, useEffect, useRef } from 'react';
import styles from './Chatbot.module.css';

const Chatbot = () => {
  const [isOpen, setIsOpen] = useState(false); // Start closed, will be opened by effect if first visit
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [error, setError] = useState(null);
  const [isDemoMode, setIsDemoMode] = useState(false);
  const messagesEndRef = useRef(null);

  // Load chat messages from localStorage on component mount
  useEffect(() => {
    const savedMessages = localStorage.getItem('chatbotMessages');

    if (savedMessages) {
      try {
        const parsedMessages = JSON.parse(savedMessages);
        if (Array.isArray(parsedMessages) && parsedMessages.length > 0) {
          setMessages(parsedMessages);
        }
      } catch (error) {
        console.error('Error parsing saved messages:', error);
        localStorage.removeItem('chatbotMessages'); // Clear corrupted data
      }
    }
  }, []);

  // Create a new chat session when the component mounts
  useEffect(() => {
    const createSession = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/sessions/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            mode: 'global_book_rag', // Use the RAG mode for book content
          }),
        });

        if (response.ok) {
          const data = await response.json();
          setSessionId(data.session_id);
          setError(null); // Clear any previous error
          setIsDemoMode(false); // Not in demo mode since backend is available
        } else {
          console.error('Failed to create session');
          // Switch to demo mode if backend is not available
          setError('Backend service not available. Switching to demo mode.');
          setIsDemoMode(true);
        }
      } catch (error) {
        console.error('Error creating session:', error);
        // Switch to demo mode if backend is not available
        setError('Backend service not available. Switching to demo mode.');
        setIsDemoMode(true);
      }
    };

    createSession();
  }, []);

  // Auto-open chat on first visit
  useEffect(() => {
    const hasOpenedBefore = localStorage.getItem('chatbotHasOpened');
    if (!hasOpenedBefore) {
      setIsOpen(true);
      localStorage.setItem('chatbotHasOpened', 'true');
    }
  }, []);

  // Save chat messages to localStorage whenever they change
  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem('chatbotMessages', JSON.stringify(messages));
    } else {
      // Clear the localStorage if there are no messages
      localStorage.removeItem('chatbotMessages');
    }
  }, [messages]);

  // Scroll to bottom of messages when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const clearChat = () => {
    setMessages([]);
    // Don't clear the session ID as that's tied to the backend connection
    // Just reset the local messages
  };

  const attemptReconnect = async () => {
    setError(null);
    setIsDemoMode(false);

    try {
      const response = await fetch('http://localhost:8000/api/sessions/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          mode: 'global_book_rag', // Use the RAG mode for book content
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setSessionId(data.session_id);
        setError(null);
        setIsDemoMode(false);
        console.log('Successfully reconnected to backend');
      } else {
        throw new Error('Backend responded with error');
      }
    } catch (error) {
      console.error('Reconnection failed:', error);
      setError('Backend service still not available. Switching to demo mode.');
      setIsDemoMode(true);
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim() || (!sessionId && !isDemoMode) || isLoading) return;

    const userMessage = {
      id: Date.now(),
      content: inputValue,
      role: 'user',
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);
    setError(null);

    if (isDemoMode) {
      // Simulate a response in demo mode
      setTimeout(() => {
        const demoResponses = [
          "I'm currently running in demo mode since the backend service is not available. In a live environment, I would search through the book content to provide you with accurate answers based on the context.",
          "That's an interesting question about humanoid robotics! In the full implementation, I would analyze the book content and provide you with specific references and answers.",
          "Great question! When the RAG API is available, I can provide detailed answers from the book content with source citations.",
          "Thanks for your question! In demo mode, I'm showing you how the interface works. The actual RAG system would provide contextually relevant answers from the book.",
          "I understand you're asking about humanoid robotics concepts. In the live system, I would search the book content and provide you with precise answers with confidence scores."
        ];

        const randomResponse = demoResponses[Math.floor(Math.random() * demoResponses.length)];

        const botMessage = {
          id: Date.now() + 1,
          content: randomResponse,
          role: 'assistant',
          sources: [{title: "Demo Mode - Book Content", file: "demo_chapter.txt"}],
          confidence_score: 0.8,
          timestamp: new Date().toISOString(),
        };

        setMessages(prev => [...prev, botMessage]);
        setIsLoading(false);
      }, 1000); // Simulate network delay
    } else {
      // Use the real backend API
      try {
        const response = await fetch(`http://localhost:8000/api/messages/${sessionId}`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            content: inputValue,
            context_validation_only: false,
          }),
        });

        if (response.ok) {
          const data = await response.json();
          const botMessage = {
            id: data.message_id,
            content: data.response,
            role: 'assistant',
            sources: data.sources,
            confidence_score: data.confidence_score,
            timestamp: data.timestamp,
          };
          setMessages(prev => [...prev, botMessage]);
        } else {
          const errorData = await response.json();
          setMessages(prev => [...prev, {
            id: Date.now(),
            content: `Sorry, I encountered an error: ${errorData.detail || 'Unknown error'}`,
            role: 'assistant',
            timestamp: new Date().toISOString(),
          }]);
        }
      } catch (error) {
        console.error('Error sending message:', error);
        setMessages(prev => [...prev, {
          id: Date.now(),
          content: 'Sorry, I encountered a connection error. Please try again.',
          role: 'assistant',
          timestamp: new Date().toISOString(),
        }]);
      } finally {
        setIsLoading(false);
      }
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  return (
    <>
      {/* Floating Chat Button - Always show and toggle */}
      <button
        className={styles.chatbotFAB}
        onClick={toggleChat}
        aria-label={isOpen ? "Close chat" : "Open chat"}
      >
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M21 15C21 15.5304 20.7893 16.0391 20.4142 16.4142C20.0391 16.7893 19.5304 17 19 17H16.58L15.5 19.45C15.4466 19.5694 15.3694 19.6766 15.2731 19.765C15.1769 19.8534 15.0634 19.9212 14.9397 19.9646C14.8159 20.008 14.6844 20.0261 14.5534 20.0179C14.4224 20.0097 14.2947 19.9754 14.1785 19.917L9.71 17.89C9.25 17.68 8.75 17.56 8.24 17.56H3C2.46957 17.56 1.96086 17.3493 1.58579 16.9742C1.21071 16.5991 1 16.0904 1 15.56V6.44C1 5.90957 1.21071 5.40086 1.58579 5.02579C1.96086 4.65071 2.46957 4.44 3 4.44H19C19.5304 4.44 20.0391 4.65071 20.4142 5.02579C20.7893 5.40086 21 5.90957 21 6.44V15Z" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M17 8L11 11L5 8" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </svg>
        {!isOpen && (
          <span className={styles.chatUnreadIndicator}></span>
        )}
      </button>

      {/* Chat Popup */}
      {isOpen && (
        <div className={styles.chatbotContainer}>
          <div className={styles.chatbotHeader}>
            <div className={styles.chatbotHeaderLeft}>
              <h3>🤖 Book Assistant</h3>
              {isDemoMode ? (
                <span className={styles.chatbotStatusDemo}>Demo Mode</span>
              ) : (
                <span className={styles.chatbotStatus}>Online</span>
              )}
            </div>
            <div className={styles.chatbotHeaderRight}>
              <button
                className={styles.chatbotClear}
                onClick={clearChat}
                aria-label="Clear chat"
                title="Clear chat history"
              >
                🗑️
              </button>
              <button className={styles.chatbotMinimize} onClick={toggleChat} aria-label="Minimize chat">
                ✕
              </button>
            </div>
          </div>

          <div className={styles.chatbotMessages}>
            {messages.length === 0 ? (
              <div className={styles.chatbotWelcome}>
                <h4>Hello! 👋</h4>
                <p>Ask me anything about humanoid robotics, AI, or the content in this book. I'm here to help!</p>
                <>
                  <div className={styles.chatbotBackendError}>
                    <p><strong>Backend Connection Issue:</strong></p>
                    <p style={{fontSize: '12px', lineHeight: '1.4'}}>{error}</p>
                    <p style={{fontSize: '12px', marginTop: '8px'}}>💡 <em>To fix: Start your RAG API server and refresh this page</em></p>
                    <p style={{fontSize: '12px', marginTop: '8px', fontWeight: 'bold', color: '#4f46e5'}}>However, you can still try the demo mode! Type a message below to see how the chatbot works.</p>
                    <button
                      className={styles.chatbotRetryBtn}
                      onClick={attemptReconnect}
                      style={{marginTop: '8px', fontSize: '11px', padding: '4px 8px', backgroundColor: '#4f46e5', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer'}}
                    >
                      🔁 Try Reconnecting
                    </button>
                  </div>
                  <div className={styles.chatbotSuggestions}>
                    <button
                      onClick={() => setInputValue('What is humanoid robotics?')}
                      className={styles.suggestionBtn}
                    >
                      What is humanoid robotics?
                    </button>
                    <button
                      onClick={() => setInputValue('Explain motion planning for robots')}
                      className={styles.suggestionBtn}
                    >
                      Explain motion planning
                    </button>
                    <button
                      onClick={() => setInputValue('How does AI help robots interact?')}
                      className={styles.suggestionBtn}
                    >
                      AI & robot interaction
                    </button>
                  </div>
                </>
              </div>
            ) : (
              messages.map((message) => (
                <div
                  key={message.id}
                  className={`${styles.chatbotMessage} ${styles[message.role]}`}
                >
                  <div className={styles.messageContent}>
                    {message.role === 'assistant' && (
                      <div className={styles.messageHeader}>
                        <span className={styles.botIcon}>🤖</span>
                        <span className={styles.botName}>Book Assistant</span>
                        {message.confidence_score !== undefined && (
                          <span className={styles.confidenceScore} title={`Confidence: ${Math.round(message.confidence_score * 100)}%`}>
                            {Math.round(message.confidence_score * 100)}%
                          </span>
                        )}
                      </div>
                    )}
                    <div className={styles.messageText}>
                      {message.content}
                    </div>
                    {message.sources && message.sources.length > 0 && (
                      <div className={styles.messageSources}>
                        <details>
                          <summary>Sources</summary>
                          <ul>
                            {message.sources.map((source, index) => (
                              <li key={index}>
                                {source.title || source.file || source.document}
                              </li>
                            ))}
                          </ul>
                        </details>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
            {isLoading && (
              <div className={`${styles.chatbotMessage} ${styles.assistant}`}>
                <div className={styles.messageContent}>
                  <div className={styles.messageHeader}>
                    <span className={styles.botIcon}>🤖</span>
                    <span className={styles.botName}>Book Assistant</span>
                  </div>
                  <div className={styles.typingIndicator}>
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {error && (
            <div className={styles.chatbotError}>
              {error}
            </div>
          )}

          <div className={styles.chatbotInputArea}>
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask a question about the book..."
              rows="1"
              className={styles.chatbotInput}
              disabled={isLoading || (!sessionId && !isDemoMode)}
            />
            <button
              onClick={sendMessage}
              disabled={isLoading || !inputValue.trim() || (!sessionId && !isDemoMode)}
              className={styles.chatbotSendBtn}
            >
              {isLoading ? (
                <span className={styles.loadingSpinner}>⏳</span>
              ) : (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M22 2L11 13" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M22 2L15 22L11 13L2 9L22 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
              )}
            </button>
          </div>
        </div>
      )}
    </>
  );
};

export default Chatbot;