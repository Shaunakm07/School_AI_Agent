'use client';

import { useState, useEffect } from 'react';

interface Subject {
  id: number;
  name: string;
  description: string;
  studentCount: number;
  difficulty: string;
}

interface ApiResponse {
  success: boolean;
  data: Subject[];
  count: number;
}

interface ChatMessage {
  id: number;
  text: string;
  isUser: boolean;
  timestamp: Date;
}

interface ChatResponse {
  success: boolean;
  response: string;
  model: string;
}

export default function Home() {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'subjects' | 'chat'>('subjects');

  useEffect(() => {
    fetchSubjects();
  }, []);

  const fetchSubjects = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:5050/api/subjects');
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data: ApiResponse = await response.json();
      setSubjects(data.data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch subjects');
      console.error('Error fetching subjects:', err);
    } finally {
      setLoading(false);
    }
  };

  const sendChatMessage = async () => {
    if (!chatInput.trim()) return;

    const userMessage: ChatMessage = {
      id: Date.now(),
      text: chatInput,
      isUser: true,
      timestamp: new Date()
    };

    setChatMessages(prev => [...prev, userMessage]);
    setChatInput('');
    setChatLoading(true);

    try {
      const response = await fetch('http://localhost:5050/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: chatInput }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data: ChatResponse = await response.json();
      
      if (data.success) {
        const aiMessage: ChatMessage = {
          id: Date.now() + 1,
          text: data.response,
          isUser: false,
          timestamp: new Date()
        };
        setChatMessages(prev => [...prev, aiMessage]);
      } else {
        throw new Error(data.response || 'Failed to get response');
      }
    } catch (err) {
      const errorMessage: ChatMessage = {
        id: Date.now() + 1,
        text: `Error: ${err instanceof Error ? err.message : 'Failed to send message'}`,
        isUser: false,
        timestamp: new Date()
      };
      setChatMessages(prev => [...prev, errorMessage]);
    } finally {
      setChatLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendChatMessage();
    }
  };

  return (
    <div className="min-h-screen bg-gray-950 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-8">
          <div className="relative inline-block">
            {/* Purple glowing blob background */}
            <div className="absolute -inset-4 bg-gradient-to-r from-purple-600/30 via-purple-500/40 to-purple-700/30 blur-2xl rounded-full animate-pulse"></div>
            <div className="absolute -inset-2 bg-gradient-to-r from-purple-400/20 via-purple-300/30 to-purple-500/20 blur-xl rounded-full"></div>
            <h1 className="relative text-6xl md:text-7xl font-extrabold text-white mb-4 tracking-tight" style={{fontFamily: 'Inter, system-ui, -apple-system, sans-serif'}}>
              Test Craft
            </h1>
          </div>
          <p className="text-lg text-gray-300 mb-4">
            Your complete study companion
          </p>
          <div className="max-w-3xl mx-auto">
            <p className="text-sm text-gray-400 leading-relaxed">
              Welcome to TestCraft, your complete study companion. Our platform is built to assist students in preparing for exams by offering a wide collection of past exam papers powered by AI.               Whether you're reviewing for an upcoming test or looking to strengthen your knowledge, TestCraft provides the right tools to help you study smarter, boost confidence, and achieve academic success.

            </p>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="mb-6">
          <div className="bg-white/5 backdrop-blur-sm rounded-lg p-2 border border-white/10">
            <nav className="flex space-x-2">
              <button
                onClick={() => setActiveTab('subjects')}
                className={`py-2 px-4 rounded-lg font-medium text-sm transition-all duration-300 ${
                  activeTab === 'subjects'
                    ? 'bg-red-500/20 backdrop-blur-md border border-red-400/50 text-red-100 shadow-lg shadow-red-500/25'
                    : 'bg-white/5 backdrop-blur-sm border border-white/10 text-gray-300 hover:bg-red-500/10 hover:text-red-200 hover:border-red-400/30'
                }`}
              >
                Subjects
              </button>
              <button
                onClick={() => setActiveTab('chat')}
                className={`py-2 px-4 rounded-lg font-medium text-sm transition-all duration-300 ${
                  activeTab === 'chat'
                    ? 'bg-blue-500/20 backdrop-blur-md border border-blue-400/50 text-blue-100 shadow-lg shadow-blue-500/25'
                    : 'bg-white/5 backdrop-blur-sm border border-white/10 text-gray-300 hover:bg-blue-500/10 hover:text-blue-200 hover:border-blue-400/30'
                }`}
              >
                AI Chat
              </button>
            </nav>
          </div>
        </div>

        {/* Subjects Tab */}
        {activeTab === 'subjects' && (
          <div className="bg-white/5 backdrop-blur-sm rounded-lg p-6 border border-white/10">
            <div className="mb-6">
              <h2 className="text-2xl font-semibold text-white">
                Subjects
              </h2>
            </div>

          {loading && (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
              <p className="mt-2 text-gray-300">Loading subjects...</p>
            </div>
          )}

          {error && (
            <div className="bg-red-900 border border-red-700 rounded-md p-4 mb-4">
              <div className="flex">
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-200">
                    Error loading subjects
                  </h3>
                  <div className="mt-2 text-sm text-red-300">
                    <p>{error}</p>
                    <p className="mt-1">
                      Make sure the Flask backend is running on port 5050
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {!loading && !error && subjects.length === 0 && (
            <div className="text-center py-8">
              <p className="text-gray-400">No subjects found</p>
            </div>
          )}

          {!loading && !error && subjects.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {subjects.map((subject) => (
                <div key={subject.id} className="relative bg-white/5 backdrop-blur-sm border border-white/10 rounded-lg p-6 transition-all duration-300 group overflow-hidden">
                  {/* Purple blob on hover */}
                  <div className="absolute top-1/2 left-1/2 w-20 h-20 -translate-x-1/2 -translate-y-1/2 bg-gradient-to-r from-purple-600/20 via-purple-500/30 to-purple-700/20 blur-2xl rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-300 scale-0 group-hover:scale-100 transform-gpu"></div>
                  <div className="absolute top-1/2 left-1/2 w-16 h-16 -translate-x-1/2 -translate-y-1/2 bg-gradient-to-r from-purple-400/15 via-purple-300/25 to-purple-500/15 blur-xl rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-300 scale-0 group-hover:scale-100 transform-gpu"></div>
                  
                  <div className="flex items-center justify-between mb-3 relative z-10">
                    <h3 className="text-lg font-semibold text-white group-hover:text-purple-300 transition-colors">{subject.name}</h3>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      subject.difficulty === 'Easy' 
                        ? 'bg-green-500/20 text-green-300 border border-green-500/30'
                        : subject.difficulty === 'Medium'
                        ? 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30'
                        : 'bg-red-500/20 text-red-300 border border-red-500/30'
                    }`}>
                      {subject.difficulty}
                    </span>
                  </div>
                  <p className="text-gray-300 text-sm mb-4 leading-relaxed relative z-10">
                    {subject.description}
                  </p>
                  <div className="flex items-center justify-between text-sm text-gray-400 relative z-10">
                    <span>{subject.studentCount} students enrolled</span>
                    <span className="text-blue-400 group-hover:text-purple-300 transition-colors">#{subject.id}</span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {!loading && !error && subjects.length > 0 && (
            <div className="mt-4 text-sm text-gray-400">
              Showing {subjects.length} subject{subjects.length !== 1 ? 's' : ''}
            </div>
          )}
          </div>
        )}

        {/* Chat Tab */}
        {activeTab === 'chat' && (
          <div className="bg-gray-800 rounded-lg shadow-md p-6">
            <div className="mb-6">
              <h2 className="text-2xl font-semibold text-white mb-2">
                AI Chat Assistant
              </h2>
              <p className="text-gray-300">
                Ask questions about students, education, or school management
              </p>
            </div>

            {/* Chat Messages */}
            <div className="h-96 overflow-y-auto border border-gray-700 rounded-lg p-4 mb-4 bg-gray-900">
              {chatMessages.length === 0 ? (
                <div className="text-center text-gray-400 py-8">
                  <p>Start a conversation with the AI assistant!</p>
                  <p className="text-sm mt-2">Try asking: "Tell me about the students"</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {chatMessages.map((message) => (
                    <div
                      key={message.id}
                      className={`flex ${message.isUser ? 'justify-end' : 'justify-start'}`}
                    >
                      <div
                        className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                          message.isUser
                            ? 'bg-blue-500 text-white'
                            : 'bg-gray-700 text-gray-200 border border-gray-600'
                        }`}
                      >
                        <p className="text-sm">{message.text}</p>
                      </div>
                    </div>
                  ))}
                  {chatLoading && (
                    <div className="flex justify-start">
                      <div className="bg-gray-700 text-gray-200 border border-gray-600 px-4 py-2 rounded-lg">
                        <div className="flex items-center space-x-2">
                          <div className="animate-pulse">AI is thinking...</div>
                          <div className="flex space-x-1">
                            <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                            <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                            <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Chat Input */}
            <div className="flex space-x-2">
              <input
                type="text"
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message here..."
                className="flex-1 px-4 py-2 border border-gray-600 rounded-lg bg-gray-700 text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                disabled={chatLoading}
              />
              <button
                onClick={sendChatMessage}
                disabled={!chatInput.trim() || chatLoading}
                className="bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 disabled:bg-gray-600/50 disabled:border-gray-600/50 text-white px-6 py-2 rounded-lg transition-all duration-300 shadow-lg hover:shadow-xl disabled:shadow-none"
              >
                {chatLoading ? 'Sending...' : 'Send'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
