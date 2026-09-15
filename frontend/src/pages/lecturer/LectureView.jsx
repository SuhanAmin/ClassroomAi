import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  getLectureById, 
  getLectureStatus, 
  uploadAudio 
} from '../../api/lectures';
import { getNotes, updateNotes, publishNotes, getPdfUrl } from '../../api/notes';
import { 
  Mic, 
  Square, 
  Upload, 
  Loader2, 
  Save, 
  BookOpen, 
  HelpCircle, 
  Lightbulb, 
  Download, 
  Globe,
  ArrowLeft,
  CheckCircle2,
  AlertCircle
} from 'lucide-react';
import './lecture_view.css';

const LecturerLectureView = () => {
  const { lectureId } = useParams();
  const navigate = useNavigate();

  const [lecture, setLecture] = useState(null);
  const [notes, setNotes] = useState(null);
  const [loading, setLoading] = useState(true);
  const [status, setStatus] = useState('idle'); // idle, recording, uploading, processing, completed, failed
  
  // Note editing states
  const [activeTab, setActiveTab] = useState('summary');
  const [editedSummary, setEditedSummary] = useState('');
  const [editedNotes, setEditedNotes] = useState([]);
  const [editedConcepts, setEditedConcepts] = useState([]);
  const [editedQuiz, setEditedQuiz] = useState([]);
  const [saving, setSaving] = useState(false);

  // Audio recording states
  const [recording, setRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerIntervalRef = useRef(null);

  const fetchLectureData = async () => {
    try {
      const lec = await getLectureById(lectureId);
      setLecture(lec);
      if (lec.status.toLowerCase() === 'uploading' && !lec.audio_path) {
        setStatus('idle');
      } else {
        setStatus(lec.status.toLowerCase());
      }

      if (lec.status === 'completed') {
        const notesData = await getNotes(lectureId);
        setNotes(notesData);
        setEditedSummary(notesData.summary || '');
        setEditedNotes(notesData.structured_notes || []);
        setEditedConcepts(notesData.key_concepts || []);
        setEditedQuiz(notesData.quiz_questions || []);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLectureData();
    return () => clearInterval(timerIntervalRef.current);
  }, [lectureId]);

  // Polling for processing status
  useEffect(() => {
    let pollInterval;
    if (status === 'processing') {
      pollInterval = setInterval(async () => {
        try {
          const res = await getLectureStatus(lectureId);
          if (res.status === 'completed') {
            clearInterval(pollInterval);
            fetchLectureData();
          } else if (res.status === 'failed') {
            clearInterval(pollInterval);
            setStatus('failed');
          }
        } catch (err) {
          console.error(err);
        }
      }, 5000);
    }
    return () => clearInterval(pollInterval);
  }, [status]);

  // Mic recording handlers
  const startRecording = async () => {
    audioChunksRef.current = [];
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await handleAudioUpload(audioBlob);
      };

      mediaRecorder.start();
      setRecording(true);
      setRecordingTime(0);
      timerIntervalRef.current = setInterval(() => {
        setRecordingTime(t => t + 1);
      }, 1000);
    } catch (err) {
      alert('Microphone access denied or not available.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && recording) {
      mediaRecorderRef.current.stop();
      // Stop all tracks on the stream
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
      setRecording(false);
      clearInterval(timerIntervalRef.current);
    }
  };

  const handleAudioUpload = async (audioBlobOrFile) => {
    setStatus('uploading');
    try {
      await uploadAudio(lectureId, audioBlobOrFile);
      setStatus('processing');
    } catch (err) {
      alert('Failed to upload audio file.');
      setStatus('idle');
    }
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      handleAudioUpload(file);
    }
  };

  const handleSaveNotes = async () => {
    setSaving(true);
    try {
      const updated = await updateNotes(lectureId, {
        summary: editedSummary,
        structured_notes: editedNotes,
        key_concepts: editedConcepts,
        quiz_questions: editedQuiz,
      });
      setNotes(updated);
    } catch (err) {
      alert('Failed to save changes.');
    } finally {
      setSaving(false);
    }
  };

  const handlePublish = async () => {
    try {
      await publishNotes(lectureId);
      alert('Lecture notes published successfully! Students can now access them.');
      navigate(`/lecturer/classes/${lecture?.class_id}`);
    } catch (err) {
      alert('Failed to publish notes.');
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs < 10 ? '0' : ''}${secs}`;
  };

  if (loading) {
    return <div style={{ padding: '3rem', textAlign: 'center' }}>Loading lecture page...</div>;
  }

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Back button */}
      <div>
        <button className="btn btn-secondary" onClick={() => navigate(`/lecturer/classes/${lecture?.class_id}`)}>
          <ArrowLeft size={16} />
          <span>Back to Course</span>
        </button>
      </div>

      {/* Header Info */}
      <div className="glass-panel" style={{ padding: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h2>{lecture?.title}</h2>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.25rem' }}>{lecture?.description}</p>
        </div>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          {status === 'completed' && (
            <>
              <a href={getPdfUrl(lectureId)} target="_blank" rel="noopener noreferrer" className="btn btn-secondary">
                <Download size={16} />
                <span>PDF Study Pack</span>
              </a>
              <button className="btn btn-primary" onClick={handlePublish}>
                <Globe size={16} />
                <span>Publish Notes</span>
              </button>
            </>
          )}
        </div>
      </div>

      {/* Audio Setup / Recorder States */}
      {status === 'idle' && (
        <div className="glass-panel" style={{ padding: '4rem 2rem', textAlign: 'center', maxWidth: '600px', margin: '2rem auto' }}>
          <Mic size={48} style={{ color: 'var(--primary)', marginBottom: '1.5rem' }} />
          <h3>Record or Upload Lecture Audio</h3>
          <p style={{ color: 'var(--text-secondary)', margin: '0.5rem 0 2rem 0' }}>
            Start recording the live classroom speech directly, or upload an audio recording file (WAV/MP3).
          </p>

          <div style={{ display: 'flex', justifyContent: 'center', gap: '1rem' }}>
            <button className="btn btn-primary" onClick={startRecording}>
              <Mic size={16} />
              <span>Record Live Speech</span>
            </button>
            
            <label className="btn btn-secondary" style={{ cursor: 'pointer' }}>
              <Upload size={16} />
              <span>Upload Audio File</span>
              <input type="file" style={{ display: 'none' }} accept="audio/*" onChange={handleFileSelect} />
            </label>
          </div>
        </div>
      )}

      {recording && (
        <div className="glass-panel" style={{ padding: '4rem 2rem', textAlign: 'center', maxWidth: '600px', margin: '2rem auto', border: '1px solid var(--primary)' }}>
          <div className="recording-glow" style={{ width: '48px', height: '48px', borderRadius: '50%', background: 'rgba(99,102,241,0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1.5rem auto' }}>
            <Mic size={24} style={{ color: 'var(--primary)' }} />
          </div>
          <h3>Lecture Recording Active...</h3>
          <p style={{ fontSize: '2rem', fontWeight: 800, margin: '1rem 0' }} className="gradient-text">
            {formatTime(recordingTime)}
          </p>
          <button className="btn btn-danger" onClick={stopRecording}>
            <Square size={16} />
            <span>Stop and Save Recording</span>
          </button>
        </div>
      )}

      {(status === 'uploading' || status === 'processing') && (
        <div className="glass-panel" style={{ padding: '4rem 2rem', textAlign: 'center', maxWidth: '600px', margin: '2rem auto' }}>
          <Loader2 size={48} className="animate-spin" style={{ color: 'var(--primary)', marginBottom: '1.5rem' }} />
          <h3>
            {status === 'uploading' ? 'Uploading Audio Track...' : 'AI Processing Pipeline Active...'}
          </h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            {status === 'uploading' 
              ? 'Transferring lecture recording data safely.' 
              : 'Whisper is transcribing speech & OpenRouter is building your study pack notes, summaries, concepts, and quizzes.'}
          </p>
        </div>
      )}

      {status === 'failed' && (
        <div className="glass-panel" style={{ padding: '4rem 2rem', textAlign: 'center', maxWidth: '600px', margin: '2rem auto', border: '1px solid var(--error)' }}>
          <AlertCircle size={48} style={{ color: 'var(--error)', marginBottom: '1.5rem' }} />
          <h3>AI Processing Failed</h3>
          <p style={{ color: 'var(--text-secondary)', margin: '0.5rem 0 2rem 0' }}>
            There was an error parsing the lecture transcript or invoking the LLM provider.
          </p>
          <button className="btn btn-secondary" onClick={() => setStatus('idle')}>
            Reset and Try Again
          </button>
        </div>
      )}

      {/* Processed Notes Editor */}
      {status === 'completed' && notes && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          
          {/* Note Tab Selectors */}
          <div style={{ display: 'flex', borderBottom: '1px solid var(--border-color)', gap: '1.5rem' }}>
            <button 
              className={`btn ${activeTab === 'summary' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('summary')}
              style={{ background: activeTab === 'summary' ? '' : 'transparent', border: 'none' }}
            >
              <CheckCircle2 size={16} />
              Summary
            </button>
            <button 
              className={`btn ${activeTab === 'structured' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('structured')}
              style={{ background: activeTab === 'structured' ? '' : 'transparent', border: 'none' }}
            >
              <BookOpen size={16} />
              Detailed Outline
            </button>
            <button 
              className={`btn ${activeTab === 'concepts' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('concepts')}
              style={{ background: activeTab === 'concepts' ? '' : 'transparent', border: 'none' }}
            >
              <Lightbulb size={16} />
              Key Concepts
            </button>
            <button 
              className={`btn ${activeTab === 'quiz' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('quiz')}
              style={{ background: activeTab === 'quiz' ? '' : 'transparent', border: 'none' }}
            >
              <HelpCircle size={16} />
              Quiz Builder
            </button>
          </div>

          {/* Editors Container */}
          <div className="glass-panel" style={{ padding: '2rem' }}>
            
            {activeTab === 'summary' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <h3>Lecture Summary</h3>
                <textarea
                  className="form-input"
                  rows="12"
                  value={editedSummary}
                  onChange={(e) => setEditedSummary(e.target.value)}
                  style={{ resize: 'vertical', lineHeight: 1.6 }}
                />
              </div>
            )}

            {activeTab === 'structured' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h3>Structured Outline Notes</h3>
                  <button className="btn btn-secondary" onClick={() => setEditedNotes([...editedNotes, { heading: '', content: '', bullet_points: [] }])}>
                    Add Topic Section
                  </button>
                </div>

                {editedNotes.map((section, idx) => (
                  <div key={idx} className="glass-panel" style={{ padding: '1.5rem', background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)' }}>
                    <div className="form-group">
                      <label className="form-label">Section Heading</label>
                      <input 
                        type="text" 
                        className="form-input" 
                        value={section.heading} 
                        onChange={(e) => {
                          const copy = [...editedNotes];
                          copy[idx].heading = e.target.value;
                          setEditedNotes(copy);
                        }}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Content Notes</label>
                      <textarea 
                        className="form-input" 
                        rows="4" 
                        value={section.content} 
                        onChange={(e) => {
                          const copy = [...editedNotes];
                          copy[idx].content = e.target.value;
                          setEditedNotes(copy);
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'concepts' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h3>Vocabulary & Key Concepts</h3>
                  <button className="btn btn-secondary" onClick={() => setEditedConcepts([...editedConcepts, { term: '', definition: '', importance: '' }])}>
                    Add Concept Term
                  </button>
                </div>

                {editedConcepts.map((item, idx) => (
                  <div key={idx} className="glass-panel" style={{ padding: '1.5rem', background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)' }}>
                    <div className="form-group">
                      <label className="form-label">Term / Subject Name</label>
                      <input 
                        type="text" 
                        className="form-input" 
                        value={item.term} 
                        onChange={(e) => {
                          const copy = [...editedConcepts];
                          copy[idx].term = e.target.value;
                          setEditedConcepts(copy);
                        }}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Definition</label>
                      <textarea 
                        className="form-input" 
                        rows="2" 
                        value={item.definition} 
                        onChange={(e) => {
                          const copy = [...editedConcepts];
                          copy[idx].definition = e.target.value;
                          setEditedConcepts(copy);
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'quiz' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h3>Quiz & Understanding Checks</h3>
                  <button className="btn btn-secondary" onClick={() => setEditedQuiz([...editedQuiz, { question: '', options: ['', '', '', ''], correct_answer: 'A', explanation: '' }])}>
                    Add Quiz Question
                  </button>
                </div>

                {editedQuiz.map((item, idx) => (
                  <div key={idx} className="glass-panel" style={{ padding: '1.5rem', background: 'rgba(255,255,255,0.01)', border: '1px solid var(--border-color)' }}>
                    <div className="form-group">
                      <label className="form-label">Question Text</label>
                      <input 
                        type="text" 
                        className="form-input" 
                        value={item.question} 
                        onChange={(e) => {
                          const copy = [...editedQuiz];
                          copy[idx].question = e.target.value;
                          setEditedQuiz(copy);
                        }}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Correct Option Letter</label>
                      <select 
                        className="form-input" 
                        value={item.correct_answer}
                        onChange={(e) => {
                          const copy = [...editedQuiz];
                          copy[idx].correct_answer = e.target.value;
                          setEditedQuiz(copy);
                        }}
                      >
                        <option value="A">A</option>
                        <option value="B">B</option>
                        <option value="C">C</option>
                        <option value="D">D</option>
                      </select>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Sticky Save Controls */}
            <div style={{ borderTop: '1px solid var(--border-color)', marginTop: '2rem', paddingTop: '1.5rem', display: 'flex', justifyContent: 'flex-end' }}>
              <button className="btn btn-primary" onClick={handleSaveNotes} disabled={saving}>
                <Save size={16} />
                <span>{saving ? 'Saving...' : 'Save Draft Changes'}</span>
              </button>
            </div>

          </div>
        </div>
      )}
    </div>
  );
};

export default LecturerLectureView;
