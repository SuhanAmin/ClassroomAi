import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getClassById } from '../../api/classes';
import { getLectures } from '../../api/lectures';
import { getDocuments, getDownloadUrl } from '../../api/documents';
import { BookOpen, FileText, MessageSquare, Sparkles, Calendar, ChevronRight, Download } from 'lucide-react';
import './student.css';

const ClassView = () => {
  const { classId } = useParams();
  const navigate = useNavigate();

  const [classroom, setClassroom] = useState(null);
  const [lectures, setLectures] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('lectures');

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
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    loadClassData();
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
