import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getClassById } from '../../api/classes';
import { getLectures } from '../../api/lectures';
import { getDocuments, getDownloadUrl } from '../../api/documents';
import { getActiveLiveSession } from '../../api/live';
import { BookOpen, FileText, MessageSquare, Sparkles, Calendar, ChevronRight, Download, Radio, Video } from 'lucide-react';
import './student.css';

const ClassView = () => {
  const { classId } = useParams();
  const navigate = useNavigate();

  const [classroom, setClassroom] = useState(null);
  const [lectures, setLectures] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [activeLiveSession, setActiveLiveSession] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('lectures');

  const checkLiveSession = async () => {
    try {
      const live = await getActiveLiveSession(classId);
      setActiveLiveSession(live);
    } catch (e) {
      // ignore
    }
  };

  useEffect(() => {
    const loadClassData = async () => {
      try {
        const classData = await getClassById(classId);
        setClassroom(classData);

        const lecturesData = await getLectures(classId);
        // Only show published lectures to students
        setLectures(lecturesData.filter(l => l.status === 'completed'));

        const docsData = await getDocuments(classId);
        setDocuments(docsData);

        await checkLiveSession();
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    loadClassData();

    // Check periodically for live classes
    const interval = setInterval(checkLiveSession, 15000);
    return () => clearInterval(interval);
  }, [classId]);

  if (loading) {
    return <div style={{ padding: '3rem', textAlign: 'center' }}>Loading class...</div>;
  }

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Banner */}
      <div className="glass-panel" style={{ padding: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1.5rem' }}>
        <div>
          <span style={{ fontSize: '0.85rem', color: 'var(--accent)', fontWeight: 600, textTransform: 'uppercase' }}>
            {classroom?.subject || 'Enrolled Course'}
          </span>
          <h2 style={{ fontSize: '2rem', marginTop: '0.25rem' }}>{classroom?.name}</h2>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>{classroom?.description}</p>
        </div>

        {/* AI Chat button */}
        <button 
          className="btn btn-primary" 
          onClick={() => navigate(`/classes/${classId}/chat`)}
          style={{ background: 'linear-gradient(135deg, var(--primary), var(--accent))', boxShadow: '0 4px 14px 0 var(--accent-glow)' }}
        >
          <MessageSquare size={18} />
          <span>Ask Class AI</span>
        </button>
      </div>

      {/* Active Live Class Banner for Students */}
      {activeLiveSession && (
        <div 
          className="glass-panel animate-fade-in" 
          style={{ 
            padding: '1.25rem 1.75rem', 
            display: 'flex', 
            justifyContent: 'space-between', 
            alignItems: 'center', 
            flexWrap: 'wrap',
            gap: '1rem',
            background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.15), rgba(249, 115, 22, 0.1))',
            border: '1px solid rgba(239, 68, 68, 0.4)',
            borderRadius: '14px',
            boxShadow: '0 8px 24px rgba(239, 68, 68, 0.15)'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              justifyContent: 'center', 
              width: 44, 
              height: 44, 
              borderRadius: '50%', 
              background: 'rgba(239, 68, 68, 0.2)',
              color: '#ef4444' 
            }}>
              <Radio size={24} className="animate-pulse" />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ 
                  display: 'inline-block', 
                  width: 8, 
                  height: 8, 
                  borderRadius: '50%', 
                  background: '#ef4444' 
                }} />
                <span style={{ fontSize: '0.75rem', fontWeight: 700, color: '#ef4444', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
                  Live Class in Progress
                </span>
              </div>
              <h3 style={{ margin: '0.25rem 0 0', fontSize: '1.2rem', fontWeight: 600 }}>
                {activeLiveSession.title}
              </h3>
            </div>
          </div>

          <button 
            className="btn" 
            onClick={() => navigate(`/live/${activeLiveSession.id}`)}
            style={{ 
              background: 'linear-gradient(135deg, #ef4444, #f97316)', 
              color: '#fff', 
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              boxShadow: '0 4px 14px rgba(239, 68, 68, 0.4)',
              padding: '0.75rem 1.5rem'
            }}
          >
            <Video size={18} />
            <span>Join Live Class</span>
          </button>
        </div>
      )}

      {/* Tabs */}
      <div style={{ display: 'flex', borderBottom: '1px solid var(--border-color)', gap: '1.5rem' }}>
        <button 
          className={`btn ${activeTab === 'lectures' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('lectures')}
          style={{ background: activeTab === 'lectures' ? '' : 'transparent', border: 'none' }}
        >
          <BookOpen size={16} />
          Lectures ({lectures.length})
        </button>
        <button 
          className={`btn ${activeTab === 'materials' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('materials')}
          style={{ background: activeTab === 'materials' ? '' : 'transparent', border: 'none' }}
        >
          <FileText size={16} />
          Materials ({documents.length})
        </button>
      </div>

      {/* Viewport */}
      <div className="tab-viewport">
        {activeTab === 'lectures' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <h3>Study Materials</h3>
            {lectures.length === 0 ? (
              <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                <Sparkles size={36} style={{ color: 'var(--text-muted)', marginBottom: '0.75rem' }} />
                <p style={{ color: 'var(--text-secondary)' }}>No study notes published by the lecturer yet.</p>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {lectures.map((lec) => (
                  <div 
                    key={lec.id} 
                    className="glass-panel" 
                    style={{ padding: '1.25rem 1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer' }}
                    onClick={() => navigate(`/student/lectures/${lec.id}`)}
                  >
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                      <h4 style={{ fontWeight: 600 }}>{lec.title}</h4>
                      <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>{lec.description}</p>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginTop: '0.25rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                          <Calendar size={12} />
                          {new Date(lec.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                    <ChevronRight size={18} style={{ color: 'var(--accent)' }} />
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'materials' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <h3>Reference Documents</h3>
            {documents.length === 0 ? (
              <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                <FileText size={36} style={{ color: 'var(--text-muted)', marginBottom: '0.75rem' }} />
                <p style={{ color: 'var(--text-secondary)' }}>No extra references uploaded by the instructor.</p>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {documents.map((doc) => (
                  <div key={doc.id} className="glass-panel" style={{ padding: '1.25rem 1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                      <div className="profile-avatar" style={{ background: 'var(--accent-glow)', color: 'var(--accent)' }}>
                        <FileText size={18} />
                      </div>
                      <div>
                        <h4 style={{ fontWeight: 600 }}>{doc.original_filename}</h4>
                        <div style={{ display: 'flex', gap: '1rem', marginTop: '0.25rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          <span>Size: {Math.round(doc.file_size / 1024)} KB</span>
                          <span>Uploaded: {new Date(doc.created_at).toLocaleDateString()}</span>
                        </div>
                      </div>
                    </div>
                    <a href={getDownloadUrl(doc.id)} target="_blank" rel="noopener noreferrer" className="btn btn-secondary" style={{ padding: '0.5rem 1rem' }}>
                      <Download size={16} />
                      <span>Download</span>
                    </a>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ClassView;
