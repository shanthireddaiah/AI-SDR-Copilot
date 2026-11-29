import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import api from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';
import CitationDrawer from '../components/CitationDrawer';

const ChatPage = () => {
  const [conversations, setConversations] = useState([]);
  const [activeConvId, setActiveConvId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputQuestion, setInputQuestion] = useState('');
  const [loadingConv, setLoadingConv] = useState(true);
  const [sending, setSending] = useState(false);
  const [companies, setCompanies] = useState([]);
  const [selectedCompanyId, setSelectedCompanyId] = useState('');
  const [activeCitation, setActiveCitation] = useState(null);
  const [copiedId, setCopiedId] = useState(null);

  const messagesEndRef = useRef(null);

  // Fetch all conversation sessions
  const fetchConversations = async () => {
    try {
      const res = await api.get('/api/chat/conversations/');
      const list = res.data.conversations || [];
      setConversations(list);
      if (list.length > 0 && !activeConvId) {
        setActiveConvId(list[0].id);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingConv(false);
    }
  };

  // Fetch companies for account grounding
  const fetchCompanies = async () => {
    try {
      const res = await api.get('/api/research/companies/');
      setCompanies(res.data.companies || []);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchConversations();
    fetchCompanies();
  }, []);

  // Fetch messages when active conversation changes
  useEffect(() => {
    if (!activeConvId) {
      setMessages([]);
      return;
    }

    const fetchMessages = async () => {
      try {
        const res = await api.get(`/api/chat/conversations/${activeConvId}/messages/`);
        setMessages(res.data.messages || []);
      } catch (err) {
        console.error(err);
      }
    };

    fetchMessages();
  }, [activeConvId]);

  // Scroll to bottom on message change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const handleCreateNewChat = async () => {
    try {
      const payload = {
        title: 'New AI Research Chat',
      };
      if (selectedCompanyId) payload.company_id = selectedCompanyId;

      const res = await api.post('/api/chat/conversations/', payload);
      setConversations([res.data, ...conversations]);
      setActiveConvId(res.data.id);
      setMessages([]);
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeleteConversation = async (convId, e) => {
    e.stopPropagation();
    if (!window.confirm('Delete this conversation thread?')) return;

    try {
      await api.delete(`/api/chat/conversations/${convId}/`);
      const remaining = conversations.filter((c) => c.id !== convId);
      setConversations(remaining);
      if (activeConvId === convId) {
        setActiveConvId(remaining.length > 0 ? remaining[0].id : null);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleSendMessage = async (e) => {
    if (e) e.preventDefault();
    const query = inputQuestion.trim();
    if (!query || sending) return;

    let targetConvId = activeConvId;

    // Auto-create conversation if none exists
    if (!targetConvId) {
      try {
        const newConv = await api.post('/api/chat/conversations/', {
          title: query.slice(0, 35) + '...',
          company_id: selectedCompanyId || null,
        });
        targetConvId = newConv.data.id;
        setActiveConvId(targetConvId);
        setConversations([newConv.data, ...conversations]);
      } catch (err) {
        console.error(err);
        return;
      }
    }

    // Optimistic user message
    const tempUserMsg = {
      id: `temp_${Date.now()}`,
      sender: 'user',
      content: query,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    setInputQuestion('');
    setSending(true);

    try {
      const res = await api.post(`/api/chat/conversations/${targetConvId}/messages/`, {
        content: query,
      });

      // Replace optimistic message and append assistant response
      setMessages((prev) => [
        ...prev.filter((m) => m.id !== tempUserMsg.id),
        res.data.user_message,
        res.data.assistant_message,
      ]);

      // Refresh conversations list to update title and order
      fetchConversations();
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        {
          id: `err_${Date.now()}`,
          sender: 'assistant',
          content: '⚠️ An error occurred while retrieving information. Please ensure backend services are active.',
          citations: [],
          created_at: new Date().toISOString(),
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  const copyToClipboard = (text, msgId) => {
    navigator.clipboard.writeText(text);
    setCopiedId(msgId);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const activeConv = conversations.find((c) => c.id === activeConvId);

  return (
    <div>
      <div className="chat-container">
        {/* Left Sidebar: Conversation Threads */}
        <div className="chat-sidebar">
          <div className="p-3 border-bottom d-flex align-items-center justify-content-between">
            <h6 className="fw-bold mb-0 text-truncate">Research Sessions</h6>
            <button className="btn btn-sm btn-enterprise-primary" onClick={handleCreateNewChat} title="Start New Conversation">
              <i className="bi bi-plus-lg"></i> New Chat
            </button>
          </div>

          {/* Account Filter */}
          <div className="p-2 border-bottom bg-surface">
            <select
              className="form-select form-select-sm"
              value={selectedCompanyId}
              onChange={(e) => setSelectedCompanyId(e.target.value)}
            >
              <option value="">Ground in: General / All Docs</option>
              {companies.map((comp) => (
                <option key={comp.id} value={comp.id}>
                  {comp.name} ({comp.industry || 'Account'})
                </option>
              ))}
            </select>
          </div>

          {/* Sessions List */}
          <div className="flex-1 overflow-auto p-2">
            {loadingConv ? (
              <LoadingSpinner message="Loading sessions..." />
            ) : conversations.length > 0 ? (
              conversations.map((conv) => (
                <div
                  key={conv.id}
                  className={`p-2 rounded mb-1 d-flex align-items-center justify-content-between cursor-pointer ${
                    activeConvId === conv.id ? 'bg-primary-subtle text-primary border-start border-3 border-primary fw-semibold' : 'hover-subtle text-muted'
                  }`}
                  onClick={() => setActiveConvId(conv.id)}
                  style={{ fontSize: '13px' }}
                >
                  <div className="text-truncate d-flex align-items-center gap-2 flex-1">
                    <i className="bi bi-chat-left-text"></i>
                    <span className="text-truncate">{conv.title || 'Untitled Session'}</span>
                  </div>
                  <button
                    className="btn btn-link text-muted p-0 ms-1 opacity-50 hover-opacity-100"
                    onClick={(e) => handleDeleteConversation(conv.id, e)}
                    title="Delete thread"
                  >
                    <i className="bi bi-x"></i>
                  </button>
                </div>
              ))
            ) : (
              <div className="text-center py-4 text-muted small">
                No chat history yet. Click "+ New Chat" to start!
              </div>
            )}
          </div>
        </div>

        {/* Right Area: Messages */}
        <div className="chat-main">
          {/* Top Bar of Active Conversation */}
          <div className="p-3 border-bottom d-flex align-items-center justify-content-between bg-surface">
            <div className="d-flex align-items-center gap-2">
              <div className="fw-bold">{activeConv?.title || 'AI Research Copilot'}</div>
              {activeConv?.company_name && (
                <span className="badge bg-light text-secondary border small">
                  <i className="bi bi-building me-1"></i> {activeConv.company_name}
                </span>
              )}
            </div>
            <div className="d-flex align-items-center gap-2">
              <span className="badge bg-success-subtle text-success small rounded-pill">
                <i className="bi bi-shield-check me-1"></i> Grounded in ChromaDB RAG
              </span>
            </div>
          </div>

          {/* Messages Flow */}
          <div className="chat-messages-area">
            {messages.length === 0 && !sending ? (
              <div className="text-center py-5">
                <div className="rounded-circle bg-primary-subtle text-primary p-3 d-inline-block mb-3">
                  <i className="bi bi-chat-dots-fill fs-2"></i>
                </div>
                <h5 className="fw-bold">Enterprise AI Document Research Copilot</h5>
                <p className="text-muted small max-w-md mx-auto mb-4" style={{ maxWidth: '480px' }}>
                  Ask questions about your uploaded PDFs, Word docs, spreadsheets, or target prospect companies.
                  All responses cite verified document sources with page numbers.
                </p>

                <div className="row g-2 justify-content-center" style={{ maxWidth: '640px', margin: '0 auto' }}>
                  {[
                    "What are the main products described in our uploaded collaterals?",
                    "What customer pain points does our platform solve?",
                    "How should I position our solution for enterprise decision-makers?",
                    "Summarize key contract terms or data points in our knowledge base."
                  ].map((starter, idx) => (
                    <div key={idx} className="col-12 col-sm-6 text-start">
                      <button
                        className="btn btn-enterprise-secondary w-100 text-start p-2 small h-100"
                        onClick={() => {
                          setInputQuestion(starter);
                        }}
                      >
                        <i className="bi bi-arrow-right-short text-primary me-1"></i>
                        {starter}
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((msg) => (
                <div key={msg.id} className={msg.sender === 'user' ? 'message-bubble-user' : 'message-bubble-ai'}>
                  {msg.sender === 'assistant' && (
                    <div className="d-flex align-items-center justify-content-between mb-2 pb-1 border-bottom">
                      <div className="d-flex align-items-center gap-2">
                        <span className="badge bg-primary text-white" style={{ fontSize: '10px' }}>AI COPILOT</span>
                        <small className="text-muted" style={{ fontSize: '11px' }}>
                          {new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </small>
                      </div>
                      <button
                        className="btn btn-sm btn-link text-muted p-0 text-decoration-none"
                        onClick={() => copyToClipboard(msg.content, msg.id)}
                        title="Copy to clipboard"
                      >
                        <i className={`bi ${copiedId === msg.id ? 'bi-check-lg text-success' : 'bi-clipboard'}`}></i>
                        <span className="small ms-1">{copiedId === msg.id ? 'Copied!' : 'Copy'}</span>
                      </button>
                    </div>
                  )}

                  <div className="markdown-body">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>

                  {/* Verified Source Citations Chips */}
                  {msg.citations && msg.citations.length > 0 && (
                    <div className="mt-3 pt-2 border-top">
                      <div className="text-muted small fw-semibold mb-1" style={{ fontSize: '11px' }}>
                        <i className="bi bi-patch-check-fill text-primary me-1"></i> VERIFIED DOCUMENT CITATIONS:
                      </div>
                      <div className="d-flex flex-wrap">
                        {msg.citations.map((cit, cIdx) => (
                          <button
                            key={cIdx}
                            className="citation-pill"
                            onClick={() => setActiveCitation(cit)}
                            title="Click to view extracted evidence snippet"
                          >
                            <i className="bi bi-file-earmark-text text-primary"></i>
                            <span>{cit.file_name}</span>
                            <span className="badge bg-secondary-subtle text-secondary" style={{ fontSize: '10px' }}>
                              p.{cit.page_number}
                            </span>
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}

            {sending && (
              <div className="message-bubble-ai d-flex align-items-center gap-2 py-3">
                <div className="spinner-grow spinner-grow-sm text-primary" role="status"></div>
                <span className="small text-muted fw-semibold">Consulting ChromaDB vector store & synthesizing answer...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Box */}
          <div className="chat-input-bar">
            <form onSubmit={handleSendMessage}>
              <div className="input-group">
                <textarea
                  className="form-control chat-textarea"
                  rows="2"
                  placeholder="Ask a question grounded in your uploaded documents and company research... (Press Enter to Send)"
                  value={inputQuestion}
                  onChange={(e) => setInputQuestion(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSendMessage();
                    }
                  }}
                  disabled={sending}
                />
                <button
                  type="submit"
                  className="btn btn-enterprise-primary px-4"
                  disabled={!inputQuestion.trim() || sending}
                >
                  {sending ? (
                    <span className="spinner-border spinner-border-sm" role="status"></span>
                  ) : (
                    <>
                      <i className="bi bi-send-fill me-1"></i> Send
                    </>
                  )}
                </button>
              </div>
              <div className="d-flex justify-content-between align-items-center mt-1 px-1">
                <small className="text-muted" style={{ fontSize: '11px' }}>
                  Grounding: <b>{selectedCompanyId ? companies.find(c => String(c.id) === String(selectedCompanyId))?.name : 'All Uploaded Documents'}</b>
                </small>
                <small className="text-muted" style={{ fontSize: '11px' }}>
                  Press <kbd className="bg-light text-dark border">Enter</kbd> to send, <kbd className="bg-light text-dark border">Shift + Enter</kbd> for newline
                </small>
              </div>
            </form>
          </div>
        </div>
      </div>

      {/* Citation Inspector Drawer */}
      <CitationDrawer citation={activeCitation} onClose={() => setActiveCitation(null)} />
    </div>
  );
};

export default ChatPage;
