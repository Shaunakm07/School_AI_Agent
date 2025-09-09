'use client';

import { useState, useEffect } from 'react';

interface Student {
  id: number;
  name: string;
  grade: string;
  subject: string;
}

interface ApiResponse {
  success: boolean;
  data: Student[];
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
  const [students, setStudents] = useState<Student[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'students' | 'chat'>('students');

  useEffect(() => {
    fetchStudents();
  }, []);

  const fetchStudents = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:5050/api/students');
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data: ApiResponse = await response.json();
      setStudents(data.data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch students');
      console.error('Error fetching students:', err);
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
    <div className="min-h-screen bg-gray-900 py-8">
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
          <p className="text-lg text-gray-300 mb-6">
            Your complete study companion
          </p>
          <div className="max-w-4xl mx-auto">
            <p className="text-gray-300 leading-relaxed">
              Welcome to TestCraft, your complete study companion. Our platform is built to assist students in preparing for exams by offering a wide collection of past exam papers powered by AI.
            </p>
            <p className="text-gray-300 leading-relaxed mt-4">
              Whether you're reviewing for an upcoming test or looking to strengthen your knowledge, TestCraft provides the right tools to help you study smarter, boost confidence, and achieve academic success.
            </p>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="mb-6">
          <div className="bg-white/5 backdrop-blur-sm rounded-lg p-2 border border-white/10">
            <nav className="flex space-x-2">
              <button
                onClick={() => setActiveTab('students')}
                className={`py-2 px-4 rounded-lg font-medium text-sm transition-all duration-300 ${
                  activeTab === 'students'
                    ? 'bg-red-500/20 backdrop-blur-md border border-red-400/50 text-red-100 shadow-lg shadow-red-500/25'
                    : 'bg-white/5 backdrop-blur-sm border border-white/10 text-gray-300 hover:bg-red-500/10 hover:text-red-200 hover:border-red-400/30'
                }`}
              >
                Students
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

        {/* Students Tab */}
        {activeTab === 'students' && (
          <div className="bg-gray-800 rounded-lg shadow-md p-6">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-semibold text-white">
                Students
              </h2>
              <button
                onClick={fetchStudents}
                className="bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 text-white px-4 py-2 rounded-lg transition-all duration-300 shadow-lg hover:shadow-xl"
              >
                Refresh
              </button>
            </div>

          {loading && (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
              <p className="mt-2 text-gray-300">Loading students...</p>
            </div>
          )}

          {error && (
            <div className="bg-red-900 border border-red-700 rounded-md p-4 mb-4">
              <div className="flex">
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-200">
                    Error loading students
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

          {!loading && !error && students.length === 0 && (
            <div className="text-center py-8">
              <p className="text-gray-400">No students found</p>
            </div>
          )}

          {!loading && !error && students.length > 0 && (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-700">
                <thead className="bg-gray-700">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                      Name
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                      Subject
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                      ID
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-gray-800 divide-y divide-gray-700">
                  {students.map((student) => (
                    <tr key={student.id} className="hover:bg-gray-700">
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-white">
                        {student.name}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                        {student.subject}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                        #{student.id}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {!loading && !error && students.length > 0 && (
            <div className="mt-4 text-sm text-gray-400">
              Showing {students.length} student{students.length !== 1 ? 's' : ''}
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
