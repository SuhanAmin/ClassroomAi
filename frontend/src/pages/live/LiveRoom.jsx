import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import {
  LiveKitRoom,
  VideoConference,
  RoomAudioRenderer,
} from '@livekit/components-react';
import '@livekit/components-styles';

import { useAuth } from '../../hooks/useAuth';
import { joinLiveSession, endLiveSession, uploadLiveRecording } from '../../api/live';
import { PhoneOff, Radio, Sparkles, Loader2, AlertCircle } from 'lucide-react';
import './live_room.css';

const LiveRoom = () => {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { user } = useAuth();

  const [token, setToken] = useState(location.state?.token || '');
  const [url, setUrl] = useState(location.state?.url || '');
  const [roomName, setRoomName] = useState(location.state?.roomName || '');
  const [loading, setLoading] = useState(!token);
  const [error, setError] = useState('');
  const [connectionFailed, setConnectionFailed] = useState(false);
  
  // Audio recording state for lecturer
  const [isEnding, setIsEnding] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  const isLecturer = user?.role === 'lecturer';

  useEffect(() => {
    const fetchToken = async () => {
      if (token && url) {
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        const data = await joinLiveSession(sessionId);
        setToken(data.token);
        setUrl(data.url);
        setRoomName(data.room_name);
      } catch (err) {
        console.error('Failed to join live session:', err);
        setError(err.response?.data?.detail || 'Unable to join the live session.');
      } finally {
        setLoading(false);
      }
    };

    fetchToken();
  }, [sessionId, token, url]);

  // Lecturer local audio recording to pipe into AI notes generator
  useEffect(() => {
    if (!isLecturer) return;

    let localStream = null;

    navigator.mediaDevices?.getUserMedia({ audio: true })
      .then((stream) => {
        localStream = stream;
        const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
        audioChunksRef.current = [];

        recorder.ondataavailable = (e) => {
          if (e.data.size > 0) {
            audioChunksRef.current.push(e.data);
          }
        };

        recorder.start(1000); // 1-second chunks
        mediaRecorderRef.current = recorder;
      })
      .catch((err) => {
        console.warn('Microphone recording not started for background lecture notes:', err);
      });

    return () => {
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
        mediaRecorderRef.current.stop();
      }
      if (localStream) {
        localStream.getTracks().forEach((t) => t.stop());
      }
    };
  }, [isLecturer]);

  const handleEndClass = async () => {
    if (!window.confirm('Are you sure you want to end this live class? This will generate AI study notes and transcript.')) {
      return;
    }

    setIsEnding(true);
    setStatusMessage('Ending live conference...');

    try {
      // 1. End session in backend
      const endedSession = await endLiveSession(sessionId);
      setStatusMessage('Session closed. Processing audio recording...');

      // 2. Stop audio recorder and get blob if available
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
        mediaRecorderRef.current.stop();
      }

      // Small delay to collect final chunks
      await new Promise((r) => setTimeout(r, 600));

      const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });

      if (audioBlob.size > 1000) {
        setStatusMessage('Uploading lecture audio to AI notes generator...');
        const file = new File([audioBlob], `live_${sessionId}.webm`, { type: 'audio/webm' });
        await uploadLiveRecording(sessionId, file);
      }

      setStatusMessage('Complete! Redirecting to lecture notes...');
      setTimeout(() => {
        if (endedSession.lecture_id) {
          navigate(`/lecturer/lectures/${endedSession.lecture_id}`);
        } else {
          navigate(-1);
        }
      }, 1000);
    } catch (err) {
      console.error('Failed to end live class:', err);
      alert('Class ended, but audio sync encountered an issue: ' + (err.response?.data?.detail || err.message));
      navigate(-1);
    } finally {
      setIsEnding(false);
    }
  };

  const handleLeaveClass = () => {
    navigate(-1);
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: '60vh', gap: '1rem' }}>
        <Loader2 className="animate-spin" size={40} style={{ color: 'var(--primary)' }} />
        <p style={{ color: 'var(--text-secondary)' }}>Connecting to Live Conference Room...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="glass-panel" style={{ maxWidth: 500, margin: '4rem auto', padding: '2.5rem', textAlign: 'center' }}>
        <AlertCircle size={48} style={{ color: '#ef4444', margin: '0 auto 1rem' }} />
        <h3 style={{ marginBottom: '0.75rem' }}>Cannot Join Live Class</h3>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>{error}</p>
        <button className="btn btn-primary" onClick={() => navigate(-1)}>
          Return to Classroom
        </button>
      </div>
    );
  }

  return (
    <div className="live-room-container animate-fade-in">
      {/* Header */}
      <div className="live-room-header">
        <div className="live-room-title-section">
          <div className="live-badge">
            <span className="live-dot" />
            <span>LIVE CLASSROOM</span>
          </div>
          <span style={{ fontWeight: 600, fontSize: '1.1rem' }}>
            {roomName || 'Interactive Session'}
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          {isLecturer ? (
            <button
              className="btn"
              onClick={handleEndClass}
              disabled={isEnding}
              style={{
                background: '#ef4444',
                color: '#fff',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                fontWeight: 600,
                boxShadow: '0 4px 14px rgba(239, 68, 68, 0.4)',
              }}
            >
              <PhoneOff size={18} />
              <span>{isEnding ? 'Ending Class...' : 'End Class & Generate Notes'}</span>
            </button>
          ) : (
            <button
              className="btn btn-secondary"
              onClick={handleLeaveClass}
              style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}
            >
              <PhoneOff size={18} />
              <span>Leave Room</span>
            </button>
          )}
        </div>
      </div>

      {/* Video Conference Room */}
      <div className="live-room-content">
        {connectionFailed ? (
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', padding: '2rem', textAlign: 'center' }}>
            <div className="glass-panel" style={{ maxWidth: '620px', padding: '2.5rem', borderRadius: '16px', background: 'rgba(30, 41, 59, 0.95)' }}>
              <AlertCircle size={44} style={{ color: '#f59e0b', marginBottom: '1rem' }} />
              <h3 style={{ fontSize: '1.35rem', marginBottom: '0.5rem' }}>LiveKit Server is Not Running</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '1.5rem', lineHeight: '1.6' }}>
                The browser could not connect to <code style={{ color: '#38bdf8' }}>{url}</code> (<span style={{ color: '#ef4444' }}>ERR_CONNECTION_REFUSED</span>).
                To enable live WebRTC video, start the LiveKit server or connect to free LiveKit Cloud.
              </p>

              <div style={{ textAlign: 'left', background: 'rgba(15, 23, 42, 0.8)', padding: '1.25rem', borderRadius: '10px', marginBottom: '1.5rem', fontSize: '0.85rem' }}>
                <p style={{ fontWeight: 600, color: '#f8fafc', marginBottom: '0.5rem' }}>Option A: Free LiveKit Cloud (No installation needed)</p>
                <ol style={{ paddingLeft: '1.25rem', margin: 0, color: 'var(--text-secondary)', lineHeight: '1.6' }}>
                  <li>Create a free account at <strong style={{ color: '#38bdf8' }}>cloud.livekit.io</strong></li>
                  <li>Copy your <strong>WebSocket URL</strong>, <strong>API Key</strong>, and <strong>API Secret</strong></li>
                  <li>Put them in <code style={{ color: '#38bdf8' }}>backend/.env</code> or <code style={{ color: '#38bdf8' }}>config.py</code></li>
                </ol>

                <p style={{ fontWeight: 600, color: '#f8fafc', marginTop: '1rem', marginBottom: '0.5rem' }}>Option B: Run locally with Docker</p>
                <code style={{ display: 'block', background: '#020617', padding: '0.6rem 0.8rem', borderRadius: '6px', color: '#10b981', overflowX: 'auto' }}>
                  docker run --rm -p 7880:7880 -p 7881:7881 -p 7882:7882/udp livekit/livekit-server --dev
                </code>
              </div>

              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
                <button 
                  className="btn btn-secondary" 
                  onClick={() => setConnectionFailed(false)}
                >
                  Retry Connection
                </button>
                <button 
                  className="btn btn-primary" 
                  onClick={handleLeaveClass}
                >
                  Return to Class
                </button>
              </div>
            </div>
          </div>
        ) : token && url ? (
          <LiveKitRoom
            serverUrl={url}
            token={token}
            connect={true}
            video={true}
            audio={true}
            data-lk-theme="default"
            style={{ height: '100%' }}
            onDisconnected={handleLeaveClass}
            onError={(err) => {
              console.error('LiveKit connection error:', err);
              setConnectionFailed(true);
            }}
          >
            <VideoConference />
            <RoomAudioRenderer />
          </LiveKitRoom>
        ) : (
          <div style={{ padding: '3rem', textAlign: 'center' }}>
            LiveKit configuration required.
          </div>
        )}
      </div>

      {/* Footer / Status bar */}
      <div className="live-room-footer">
        <div className="recording-indicator">
          <Radio size={16} className="animate-pulse" />
          <span>
            {isLecturer
              ? 'Realtime Lecture Audio Sync Active — Notes & Transcript will be compiled automatically.'
              : 'Live Lecture in session. You can listen and participate.'}
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          <Sparkles size={14} style={{ color: 'var(--accent)' }} />
          <span>Online Mode Powered by LiveKit & LectureAI</span>
        </div>
      </div>

      {/* Modal for ending/processing */}
      {isEnding && (
        <div className="live-modal-overlay">
          <div className="live-modal animate-fade-in">
            <Loader2 className="animate-spin" size={48} style={{ color: 'var(--primary)', margin: '0 auto 1.5rem' }} />
            <h3 style={{ marginBottom: '0.75rem' }}>Finalizing Live Class</h3>
            <p style={{ color: 'var(--text-secondary)' }}>{statusMessage}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default LiveRoom;
