import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  getChatSessions as apiGetSessions, 
  createChatSession as apiCreateSession, 
  sendMessage as apiSendMessage, 
  getChatHistory as apiGetHistory,
  sendVoiceMessage as apiSendVoiceMessage
} from '../../api/chat';
import { 
  MessageSquare, 
  Send, 
  Plus, 
  ArrowLeft,
  Sparkles,
  User,
  Cpu,
  FileText,
  Mic,
  Square,
  Volume2,
  VolumeX
} from 'lucide-react';
import './chat.css';

const ChatPage = () => {
  const { classId } = useParams();
  const navigate = useNavigate();

  const [sessions, setSessions] = useState([]);
  const [activeSession, setActiveSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  
  const [loadingSessions, setLoadingSessions] = useState(true);
  const [sending, setSending] = useState(false);

  // Voice recording & playback states
  const [isRecording, setIsRecording] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const [autoplayAudio, setAutoplayAudio] = useState(true);
  const [playingMessageId, setPlayingMessageId] = useState(null);

  const messagesEndRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const audioRef = useRef(new Audio());

  // Setup audio player event handlers
  useEffect(() => {
    const player = audioRef.current;
    
    const handleEnded = () => {
      setPlayingMessageId(null);
    };

    const handlePause = () => {
      setPlayingMessageId(null);
    };

    player.addEventListener('ended', handleEnded);
    player.addEventListener('pause', handlePause);

    return () => {
      player.removeEventListener('ended', handleEnded);
      player.removeEventListener('pause', handlePause);
      player.pause();
    };
  }, []);

  const loadSessions = async () => {
    try {
      const data = await apiGetSessions(classId);
      setSessions(data);
      if (data.length > 0) {
        selectSession(data[0]);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingSessions(false);
    }
  };

  const selectSession = async (session) => {
    // Stop any playing audio
    audioRef.current.pause();
    setPlayingMessageId(null);

    setActiveSession(session);
    try {
      const history = await apiGetHistory(session.id);
      setMessages(history.messages || []);
    } catch (err) {
      console.error(err);
    }
  };

  const handleCreateSession = async () => {
    // Stop any playing audio
    audioRef.current.pause();
    setPlayingMessageId(null);

    const title = `Discussion ${sessions.length + 1}`;
    try {
      const newSession = await apiCreateSession(classId, title);
      setSessions([newSession, ...sessions]);
      setActiveSession(newSession);
      setMessages([]);
    } catch (err) {
      console.error(err);
    }
  };

  const playMessageAudio = async (messageId, audioUrl) => {
    const player = audioRef.current;

    // If clicking same playing audio, pause it
    if (playingMessageId === messageId) {
      player.pause();
      setPlayingMessageId(null);
      return;
    }

    try {
      // Stop any currently playing audio first and wait for it to settle
      if (!player.paused) {
        player.pause();
      }
      player.currentTime = 0;

      // Resolve correct full path using Vite env variables
      const rawApiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
      const baseApiUrl = rawApiUrl.endsWith('/api') ? rawApiUrl.slice(0, -4) : rawApiUrl;
      const fullAudioUrl = `${baseApiUrl}${audioUrl}`;

      // Append a cache-busting token to force fresh fetch (avoids stale 0-byte cache)
      const token = localStorage.getItem('access_token');
      const separator = fullAudioUrl.includes('?') ? '&' : '?';
      const authenticatedUrl = token
        ? `${fullAudioUrl}${separator}token=${encodeURIComponent(token)}`
        : fullAudioUrl;

      player.src = authenticatedUrl;
      setPlayingMessageId(messageId);

      // Wait for enough data to be loaded before playing
      await new Promise((resolve, reject) => {
        const onCanPlay = () => { cleanup(); resolve(); };
        const onError = () => { cleanup(); reject(player.error || new Error('Audio load failed')); };
        const cleanup = () => {
          player.removeEventListener('canplaythrough', onCanPlay);
          player.removeEventListener('error', onError);
        };
        player.addEventListener('canplaythrough', onCanPlay, { once: true });
        player.addEventListener('error', onError, { once: true });
        player.load();
      });

      await player.play();
    } catch (err) {
      // Ignore AbortError — it just means playback was interrupted intentionally
      if (err.name !== 'AbortError') {
        console.error("Audio playback failed:", err);
      }
      setPlayingMessageId(null);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || !activeSession || sending) return;

    const userText = inputValue;
    setInputValue('');
    setSending(true);

    // Append user message local immediately
    const tempUserMsg = {
      id: Date.now(),
      role: 'user',
      content: userText,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg]);

    try {
      const reply = await apiSendMessage(activeSession.id, userText);
      setMessages(prev => [...prev, reply]);

      // Automatically play response if autoplay is enabled
      if (autoplayAudio && reply.audio_url) {
        // Add a small delay for natural feeling
        setTimeout(() => {
          playMessageAudio(reply.id, reply.audio_url);
        }, 600);
      }
    } catch (err) {
      setMessages(prev => [
        ...prev,
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: 'I encountered an error querying the class vectors. Make sure documents are processed.',
          created_at: new Date().toISOString()
        }
      ]);
    } finally {
      setSending(false);
    }
  };

  // Voice recording handlers
  const startRecording = async () => {
    audioChunksRef.current = [];
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      recorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        // Release mic
        stream.getTracks().forEach(track => track.stop());
        await handleSendVoiceMessage(audioBlob);
      };

      mediaRecorderRef.current = recorder;
      recorder.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Microphone access error:", err);
      alert("Could not access microphone. Please check classroom/site permissions.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const handleSendVoiceMessage = async (audioBlob) => {
    if (!activeSession || transcribing) return;

    setTranscribing(true);

    // Append temporary transcribing message
    const tempUserMsgId = Date.now();
    const tempUserMsg = {
      id: tempUserMsgId,
      role: 'user',
      content: '🎙️ Transcribing voice command...',
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg]);

    try {
      const data = await apiSendVoiceMessage(activeSession.id, audioBlob);
      
      // Update transcribed text and append assistant reply
      setMessages(prev => {
        const updated = prev.map(m => 
          m.id === tempUserMsgId ? { ...m, content: `🎙️ ${data.user_message.content}` } : m
        );
        return [...updated, data.assistant_message];
      });

      // Autoplay voice response
      if (autoplayAudio && data.assistant_message.audio_url) {
        setTimeout(() => {
          playMessageAudio(data.assistant_message.id, data.assistant_message.audio_url);
        }, 600);
      }
    } catch (err) {
      console.error("Voice command error:", err);
      setMessages(prev => {
        // Remove temp and show error
        const filtered = prev.filter(m => m.id !== tempUserMsgId);
        return [
          ...filtered,
          {
            id: Date.now() + 1,
            role: 'assistant',
            content: 'Sorry, I couldn\'t process or transcribe that voice command. Please make sure your microphone is clear and try again.',
            created_at: new Date().toISOString()
          }
        ];
      });
    } finally {
      setTranscribing(false);
    }
  };

  useEffect(() => {
    loadSessions();
  }, [classId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="chat-container animate-fade-in">
      
      {/* Sidebar: Past Sessions */}
      <div className="chat-sessions-sidebar glass-panel">
        <div style={{ paddingBottom: '1rem', borderBottom: '1px solid var(--border-color)', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          <button className="btn btn-secondary" onClick={() => navigate(-1)} style={{ padding: '0.5rem' }}>
            <ArrowLeft size={16} />
            <span>Back</span>
          </button>
          
          <button className="btn btn-primary" onClick={handleCreateSession} style={{ width: '100%' }}>
            <Plus size={16} />
            <span>New Chat Session</span>
          </button>
        </div>

        <div className="session-list">
          {loadingSessions ? (
            <div style={{ padding: '1rem', color: 'var(--text-muted)' }}>Loading...</div>
          ) : sessions.length === 0 ? (
            <div style={{ padding: '1rem', color: 'var(--text-muted)', fontSize: '0.85rem' }}>No discussions yet.</div>
          ) : (
            sessions.map(s => (
              <div 
                key={s.id} 
                className={`session-item ${activeSession?.id === s.id ? 'active' : ''}`}
                onClick={() => selectSession(s)}
              >
                <MessageSquare size={16} />
                <span>{s.title}</span>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Main Chat Interface */}
      <div className="chat-main glass-panel">
        {activeSession ? (
          <>
            {/* Header info */}
            <div className="chat-main-header">
              <Sparkles size={18} style={{ color: 'var(--accent)' }} />
              <div>
                <h4 style={{ fontWeight: 700 }}>{activeSession.title}</h4>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Discussing course materials and reference files</p>
              </div>

              {/* Auto-play audio response toggle switch */}
              <div className="header-controls">
                <label className="autoplay-toggle">
                  {autoplayAudio ? <Volume2 size={16} /> : <VolumeX size={16} />}
                  <span>Auto-play voice</span>
                  <input 
                    type="checkbox" 
                    checked={autoplayAudio}
                    onChange={(e) => setAutoplayAudio(e.target.checked)}
                  />
                </label>
              </div>
            </div>

            {/* Conversation Window */}
            <div className="chat-messages-viewport">
              {messages.map((msg) => {
                const isStudent = msg.role === 'user' || msg.sender_role === 'student' || msg.sender_role === 'user';
                const isPlaying = playingMessageId === msg.id;
                
                return (
                  <div key={msg.id} className={`message-row ${isStudent ? 'user-row' : 'bot-row'}`}>
                    <div className="message-avatar">
                      {isStudent ? <User size={16} /> : <Cpu size={16} />}
                    </div>
                    <div className="message-content-wrapper">
                      <div className="message-bubble">
                        {msg.content}
                      </div>

                      {/* Audio playback button for assistant responses */}
                      {!isStudent && msg.audio_url && (
                        <div className="audio-control-bar">
                          <button 
                            className={`play-audio-btn ${isPlaying ? 'playing' : ''}`}
                            onClick={() => playMessageAudio(msg.id, msg.audio_url)}
                          >
                            {isPlaying ? <Volume2 size={14} /> : <Volume2 size={14} style={{ opacity: 0.7 }} />}
                            <span>{isPlaying ? 'Playing cloned voice' : 'Listen cloned voice'}</span>
                            {isPlaying && (
                              <div className="audio-wave-mini">
                                <span></span>
                                <span></span>
                                <span></span>
                              </div>
                            )}
                          </button>
                        </div>
                      )}

                      {/* Display citations/sources if available */}
                      {!isStudent && (msg.citations?.length > 0 || msg.metadata?.citations?.length > 0) && (
                        <div className="citations-list" style={{ marginTop: '0.5rem' }}>
                          <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Cited references:</span>
                          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginTop: '0.25rem' }}>
                            {(msg.citations || msg.metadata.citations).map((cite, cIdx) => (
                              <div key={cIdx} className="citation-badge" title={cite.text || cite.content}>
                                <FileText size={10} />
                                <span>[Source {cite.index || cIdx + 1}]</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
              
              {/* Transcribing indicator */}
              {transcribing && (
                <div className="transcribing-indicator-bubble animate-pulse">
                  <Sparkles size={14} className="animate-spin" style={{ color: 'var(--accent)' }} />
                  <span>Lecturer's AI Assistant is transcribing your speech...</span>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* Message input */}
            <form className="chat-input-bar" onSubmit={handleSendMessage}>
              <input 
                type="text" 
                className="form-input" 
                placeholder={isRecording ? "Listening to your microphone..." : "Ask about formulas, outline sections, or reference pdfs..."}
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                disabled={sending || isRecording || transcribing}
              />

              {/* Recording waveform indicator */}
              {isRecording && (
                <div className="voice-waveform-container">
                  <div className="voice-waveform-dot" style={{ animationDelay: '0.1s' }}></div>
                  <div className="voice-waveform-dot" style={{ animationDelay: '0.3s' }}></div>
                  <div className="voice-waveform-dot" style={{ animationDelay: '0.5s' }}></div>
                  <div className="voice-waveform-dot" style={{ animationDelay: '0.2s' }}></div>
                  <div className="voice-waveform-dot" style={{ animationDelay: '0.4s' }}></div>
                  <span style={{ marginLeft: '0.5rem' }}>Recording...</span>
                </div>
              )}

              {/* Microphone Button */}
              <button 
                type="button" 
                className={`voice-btn ${isRecording ? 'recording' : ''}`}
                onClick={isRecording ? stopRecording : startRecording}
                disabled={sending || transcribing}
                title={isRecording ? "Stop recording voice command" : "Record voice command"}
              >
                {isRecording ? <Square size={16} /> : <Mic size={16} />}
              </button>

              <button 
                type="submit" 
                className="btn btn-primary" 
                style={{ padding: '0.75rem' }} 
                disabled={sending || isRecording || transcribing || !inputValue.trim()}
              >
                <Send size={16} />
              </button>
            </form>
          </>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', gap: '1rem', color: 'var(--text-secondary)' }}>
            <Sparkles size={48} style={{ color: 'var(--primary)', opacity: 0.5 }} />
            <h3>Ask Class RAG AI Agent</h3>
            <p>Start a new discussion thread or select an existing conversation from the sidebar.</p>
          </div>
        )}
      </div>

    </div>
  );
};

export default ChatPage;
