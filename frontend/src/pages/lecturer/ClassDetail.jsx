import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  getClassById, 
  getMembers, 
  approveMember, 
  rejectMember, 
  generateInvite,
  getAnalytics,
  updateClass,
  getVoiceCloneStatus,
  uploadVoiceCloneSample,
  removeVoiceClone,
  toggleVoiceCloning
} from '../../api/classes';
import { getLectures, createLecture } from '../../api/lectures';
import { getDocuments, uploadDocument } from '../../api/documents';
import { startLiveSession, getActiveLiveSession } from '../../api/live';
import { 
  Users, 
  BookOpen, 
  FileText, 
  BarChart, 
  Plus, 
  Settings, 
  Copy, 
  Check,
  RefreshCw,
  Upload,
  Calendar,
  Sparkles,
  Play,
  X,
  Mic,
  Volume2,
  VolumeX,
  Trash2,
  Shield,
  AlertCircle,
  Zap,
  Video,
  Radio
} from 'lucide-react';
import './lecturer.css';

const ClassDetail = () => {
  const { classId } = useParams();
  const navigate = useNavigate();

  const [classroom, setClassroom] = useState(null);
  const [lectures, setLectures] = useState([]);
  const [members, setMembers] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  
  const [activeTab, setActiveTab] = useState('lectures');
  const [loading, setLoading] = useState(true);
  
  // Invite states
  const [copied, setCopied] = useState(false);
  const [refreshingInvite, setRefreshingInvite] = useState(false);

  // New Lecture Form Modal (Offline Mode)
  const [isLectureModalOpen, setIsLectureModalOpen] = useState(false);
  const [lectureTitle, setLectureTitle] = useState('');
  const [lectureDesc, setLectureDesc] = useState('');
  const [creatingLecture, setCreatingLecture] = useState(false);

  // Live Session Modal (Online Mode)
  const [activeLiveSession, setActiveLiveSession] = useState(null);
  const [isLiveModalOpen, setIsLiveModalOpen] = useState(false);
  const [liveTitle, setLiveTitle] = useState('');
  const [startingLive, setStartingLive] = useState(false);

  // Document Upload States
  const [uploadingDoc, setUploadingDoc] = useState(false);
  const [uploadError, setUploadError] = useState('');

  // Class settings states
  const [editName, setEditName] = useState('');
  const [editDesc, setEditDesc] = useState('');
  const [editSubject, setEditSubject] = useState('');
  const [editVoiceProfile, setEditVoiceProfile] = useState('en-IN-PrabhatNeural');
  const [savingSettings, setSavingSettings] = useState(false);
  const [settingsSuccess, setSettingsSuccess] = useState('');

  // Voice clone states
  const [cloneStatus, setCloneStatus] = useState(null);
  const [uploadingClone, setUploadingClone] = useState(false);
  const [cloneMessage, setCloneMessage] = useState('');
  const [cloneError, setCloneError] = useState('');

  const loadAllData = async () => {
    try {
      const classData = await getClassById(classId);
      setClassroom(classData);
      setEditName(classData.name || '');
      setEditDesc(classData.description || '');
      setEditSubject(classData.subject || '');
      setEditVoiceProfile(classData.voice_profile || 'en-IN-PrabhatNeural');

      const lecturesData = await getLectures(classId);
      setLectures(lecturesData);

      const membersData = await getMembers(classId);
      setMembers(membersData);

      const docsData = await getDocuments(classId);
      setDocuments(docsData);

      const analyticsData = await getAnalytics(classId);
      setAnalytics(analyticsData);

      // Load active live session
      try {
        const liveData = await getActiveLiveSession(classId);
        setActiveLiveSession(liveData);
      } catch (e) {
        console.warn('Active live session check failed:', e);
      }

      // Load voice clone status
      try {
        const cloneData = await getVoiceCloneStatus(classId);
        setCloneStatus(cloneData);
      } catch (e) {
        console.warn('Voice clone status not available:', e);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAllData();
  }, [classId]);

  const handleStartLive = async (e) => {
    e.preventDefault();
    if (!liveTitle.trim()) return;

    try {
      setStartingLive(true);
      const data = await startLiveSession(classId, liveTitle.trim());
      setIsLiveModalOpen(false);
      navigate(`/live/${data.session_id}`, {
        state: {
          token: data.token,
          url: data.url,
          roomName: data.room_name,
        },
      });
    } catch (err) {
      console.error('Failed to start live session:', err);
      alert('Could not start live class: ' + (err.response?.data?.detail || err.message));
    } finally {
      setStartingLive(false);
    }
  };

  const handleCopyInvite = () => {
    if (classroom?.invite_code) {
      navigator.clipboard.writeText(classroom.invite_code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleRegenerateInvite = async () => {
    setRefreshingInvite(true);
    try {
      const response = await generateInvite(classId);
      setClassroom({ ...classroom, invite_code: response.invite_code });
    } catch (err) {
      console.error(err);
    } finally {
      setRefreshingInvite(false);
    }
  };

  const handleCreateLecture = async (e) => {
    e.preventDefault();
    setCreatingLecture(true);
    try {
      const newLec = await createLecture(classId, lectureTitle, lectureDesc);
      setLectures([newLec, ...lectures]);
      setIsLectureModalOpen(false);
      setLectureTitle('');
      setLectureDesc('');
      
      // Navigate to recording / detail view
      navigate(`/lecturer/lectures/${newLec.id}`);
    } catch (err) {
      console.error(err);
    } finally {
      setCreatingLecture(false);
    }
  };

  const handleMemberAction = async (memberId, action) => {
    try {
      if (action === 'approve') {
        await approveMember(classId, memberId);
      } else {
        await rejectMember(classId, memberId);
      }
      // Reload members list
      const membersData = await getMembers(classId);
      setMembers(membersData);
      
      // Reload analytics
      const analyticsData = await getAnalytics(classId);
      setAnalytics(analyticsData);
    } catch (err) {
      console.error(err);
    }
  };

  const handleDocUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploadingDoc(true);
    setUploadError('');
    try {
      await uploadDocument(classId, file);
      const docsData = await getDocuments(classId);
      setDocuments(docsData);
    } catch (err) {
      setUploadError(err.response?.data?.detail || 'Document upload failed');
    } finally {
      setUploadingDoc(false);
    }
  };

  const handleSaveSettings = async (e) => {
    e.preventDefault();
    setSavingSettings(true);
    setSettingsSuccess('');
    try {
      const updated = await updateClass(classId, {
        name: editName,
        description: editDesc,
        subject: editSubject,
        voice_profile: editVoiceProfile
      });
      setClassroom(updated);
      setSettingsSuccess('Classroom settings saved successfully!');
      setTimeout(() => setSettingsSuccess(''), 3000);
    } catch (err) {
      console.error(err);
      alert('Failed to save classroom settings.');
    } finally {
      setSavingSettings(false);
    }
  };

  if (loading) {
    return <div style={{ padding: '3rem', textAlign: 'center' }}>Loading class details...</div>;
  }

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Banner / Header info */}
      <div className="glass-panel" style={{ padding: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1.5rem' }}>
        <div>
          <span style={{ fontSize: '0.85rem', color: 'var(--primary)', fontWeight: 600, textTransform: 'uppercase' }}>
            {classroom?.subject || 'Class Details'}
          </span>
          <h2 style={{ fontSize: '2rem', marginTop: '0.25rem' }}>{classroom?.name}</h2>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem', maxWidth: '600px' }}>{classroom?.description}</p>
        </div>

        {/* Invite Code Box */}
        <div className="glass-panel" style={{ padding: '1rem 1.5rem', display: 'flex', flexDirection: 'column', gap: '0.5rem', background: 'rgba(255,255,255,0.01)', border: '1px dashed var(--border-color)' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 500 }}>INVITE CODE</span>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <span style={{ fontFamily: 'monospace', fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)', letterSpacing: '2px' }}>
              {classroom?.invite_code || '---'}
            </span>
            <div style={{ display: 'flex', gap: '0.25rem' }}>
              <button className="btn btn-secondary" style={{ padding: '0.4rem' }} onClick={handleCopyInvite} title="Copy code">
                {copied ? <Check size={16} style={{ color: 'var(--success)' }} /> : <Copy size={16} />}
              </button>
              <button 
                className="btn btn-secondary" 
                style={{ padding: '0.4rem' }} 
                onClick={handleRegenerateInvite} 
                disabled={refreshingInvite}
                title="Regenerate code"
              >
                <RefreshCw size={16} className={refreshingInvite ? 'animate-spin' : ''} />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Tabs selectors */}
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
          className={`btn ${activeTab === 'students' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('students')}
          style={{ background: activeTab === 'students' ? '' : 'transparent', border: 'none' }}
        >
          <Users size={16} />
          Students ({members.length})
        </button>
        <button 
          className={`btn ${activeTab === 'materials' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('materials')}
          style={{ background: activeTab === 'materials' ? '' : 'transparent', border: 'none' }}
        >
          <FileText size={16} />
          Materials ({documents.length})
        </button>
        <button 
          className={`btn ${activeTab === 'analytics' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('analytics')}
          style={{ background: activeTab === 'analytics' ? '' : 'transparent', border: 'none' }}
        >
          <BarChart size={16} />
          Analytics
        </button>
        <button 
          className={`btn ${activeTab === 'settings' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('settings')}
          style={{ background: activeTab === 'settings' ? '' : 'transparent', border: 'none' }}
        >
          <Settings size={16} />
          Settings
        </button>
      </div>

      {/* Tab Panel Content */}
      <div className="tab-viewport">
        {activeTab === 'lectures' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {/* Active Live Session Alert Banner */}
            {activeLiveSession && (
              <div 
                className="glass-panel" 
                style={{ 
                  padding: '1.25rem 1.5rem', 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center',
                  background: 'rgba(239, 68, 68, 0.1)',
                  border: '1px solid rgba(239, 68, 68, 0.3)',
                  borderRadius: '12px'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <div style={{ width: 10, height: 10, borderRadius: '50%', background: '#ef4444', animation: 'pulse 1.5s infinite' }} />
                  <div>
                    <h4 style={{ margin: 0, color: '#f87171' }}>Live Class In Progress</h4>
                    <p style={{ margin: '0.2rem 0 0 0', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      "{activeLiveSession.title}" is currently active.
                    </p>
                  </div>
                </div>
                <button 
                  className="btn" 
                  onClick={() => navigate(`/live/${activeLiveSession.id}`)}
                  style={{ background: '#ef4444', color: '#fff', fontWeight: 600 }}
                >
                  <Video size={16} />
                  <span>Resume Live Class</span>
                </button>
              </div>
            )}

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
              <h3>Class Lectures</h3>
              
              <div style={{ display: 'flex', gap: '0.75rem' }}>
                <button 
                  className="btn" 
                  onClick={() => setIsLiveModalOpen(true)}
                  style={{ 
                    background: 'linear-gradient(135deg, #ef4444, #f97316)', 
                    color: '#fff',
                    fontWeight: 600,
                    boxShadow: '0 4px 14px rgba(239, 68, 68, 0.35)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem'
                  }}
                >
                  <Radio size={16} />
                  <span>Go Live (Online Mode)</span>
                </button>

                <button className="btn btn-secondary" onClick={() => setIsLectureModalOpen(true)}>
                  <Plus size={16} />
                  <span>Record Offline</span>
                </button>
              </div>
            </div>

            {lectures.length === 0 ? (
              <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                <BookOpen size={36} style={{ color: 'var(--text-muted)', marginBottom: '0.75rem' }} />
                <p style={{ color: 'var(--text-secondary)' }}>No lectures created yet for this class.</p>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {lectures.map((lec) => (
                  <div 
                    key={lec.id} 
                    className="glass-panel" 
                    style={{ padding: '1.25rem 1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer' }}
                    onClick={() => navigate(`/lecturer/lectures/${lec.id}`)}
                  >
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                      <h4 style={{ fontWeight: 600 }}>{lec.title}</h4>
                      <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>{lec.description}</p>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginTop: '0.25rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                          <Calendar size={12} />
                          {new Date(lec.created_at).toLocaleDateString()}
                        </span>
                        <span style={{ textTransform: 'capitalize', color: lec.status === 'completed' ? 'var(--success)' : 'var(--warning)', fontWeight: 600 }}>
                          {lec.status}
                        </span>
                      </div>
                    </div>
                    <Play size={18} style={{ color: 'var(--primary)' }} />
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'students' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <h3>Course Registrations</h3>
            
            {members.length === 0 ? (
              <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                <Users size={36} style={{ color: 'var(--text-muted)', marginBottom: '0.75rem' }} />
                <p style={{ color: 'var(--text-secondary)' }}>No students registered or pending approval.</p>
              </div>
            ) : (
              <div className="glass-panel" style={{ overflow: 'hidden' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ background: 'rgba(255,255,255,0.02)', borderBottom: '1px solid var(--border-color)' }}>
                      <th style={{ padding: '1rem' }}>Name</th>
                      <th style={{ padding: '1rem' }}>Email</th>
                      <th style={{ padding: '1rem' }}>Joined Date</th>
                      <th style={{ padding: '1rem' }}>Status</th>
                      <th style={{ padding: '1rem', textRight: 'true' }}>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {members.map((member) => (
                      <tr key={member.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                        <td style={{ padding: '1rem', fontWeight: 600 }}>{member.student?.full_name}</td>
                        <td style={{ padding: '1rem', color: 'var(--text-secondary)' }}>{member.student?.email}</td>
                        <td style={{ padding: '1rem', color: 'var(--text-muted)' }}>
                          {new Date(member.joined_at).toLocaleDateString()}
                        </td>
                        <td style={{ padding: '1rem' }}>
                          <span style={{ 
                            fontSize: '0.8rem', 
                            fontWeight: 600, 
                            padding: '0.2rem 0.5rem', 
                            borderRadius: 'var(--radius-sm)',
                            textTransform: 'uppercase',
                            background: member.status === 'approved' ? 'rgba(16,185,129,0.1)' : member.status === 'pending' ? 'rgba(245,158,11,0.1)' : 'rgba(239,68,68,0.1)',
                            color: member.status === 'approved' ? 'var(--success)' : member.status === 'pending' ? 'var(--warning)' : 'var(--error)'
                          }}>
                            {member.status}
                          </span>
                        </td>
                        <td style={{ padding: '1rem' }}>
                          {member.status === 'pending' && (
                            <div style={{ display: 'flex', gap: '0.5rem' }}>
                              <button 
                                className="btn btn-primary" 
                                style={{ padding: '0.3rem 0.75rem', fontSize: '0.8rem' }}
                                onClick={() => handleMemberAction(member.id, 'approve')}
                              >
                                Approve
                              </button>
                              <button 
                                className="btn btn-secondary" 
                                style={{ padding: '0.3rem 0.75rem', fontSize: '0.8rem', color: 'var(--error)' }}
                                onClick={() => handleMemberAction(member.id, 'reject')}
                              >
                                Reject
                              </button>
                            </div>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {activeTab === 'materials' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3>Lecture Materials</h3>
              <label className="btn btn-primary" style={{ cursor: 'pointer' }}>
                <Upload size={16} />
                <span>Upload Document</span>
                <input 
                  type="file" 
                  style={{ display: 'none' }} 
                  onChange={handleDocUpload}
                  accept=".pdf,.docx,.doc,.pptx,.ppt"
                  disabled={uploadingDoc}
                />
              </label>
            </div>

            {uploadError && <div className="error-message">{uploadError}</div>}
            {uploadingDoc && <div style={{ color: 'var(--primary)' }}>Uploading document & extracting text...</div>}

            {documents.length === 0 ? (
              <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                <FileText size={36} style={{ color: 'var(--text-muted)', marginBottom: '0.75rem' }} />
                <p style={{ color: 'var(--text-secondary)' }}>No uploaded materials or external readings.</p>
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
                          <span style={{ color: doc.processing_status === 'completed' ? 'var(--success)' : 'var(--warning)' }}>
                            Status: {doc.processing_status}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'analytics' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <h3>Class Metrics</h3>
            {analytics ? (
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem' }}>
                <div className="glass-panel" style={{ padding: '1.5rem', textAlign: 'center' }}>
                  <h4 style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Enrolled Students</h4>
                  <p style={{ fontSize: '2.5rem', fontWeight: 800, marginTop: '0.5rem', color: 'var(--primary)' }}>
                    {analytics.members?.total || 0}
                  </p>
                  {analytics.members?.pending > 0 && (
                    <span style={{ fontSize: '0.8rem', color: 'var(--warning)' }}>
                      {analytics.members.pending} Pending approval
                    </span>
                  )}
                </div>

                <div className="glass-panel" style={{ padding: '1.5rem', textAlign: 'center' }}>
                  <h4 style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Lectures Completed</h4>
                  <p style={{ fontSize: '2.5rem', fontWeight: 800, marginTop: '0.5rem', color: 'var(--accent)' }}>
                    {analytics.lectures?.completed || 0}
                  </p>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    Out of {analytics.lectures?.total || 0} total
                  </span>
                </div>

                <div className="glass-panel" style={{ padding: '1.5rem', textAlign: 'center' }}>
                  <h4 style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Knowledge Materials</h4>
                  <p style={{ fontSize: '2.5rem', fontWeight: 800, marginTop: '0.5rem', color: 'var(--secondary)' }}>
                    {analytics.documents?.total || 0}
                  </p>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    PDFs/DOCX indexing in chatbot
                  </span>
                </div>

                <div className="glass-panel" style={{ padding: '1.5rem', textAlign: 'center' }}>
                  <h4 style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>AI Assistant Sessions</h4>
                  <p style={{ fontSize: '2.5rem', fontWeight: 800, marginTop: '0.5rem', color: 'var(--text-primary)' }}>
                    {analytics.chat?.sessions || 0}
                  </p>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    {analytics.chat?.messages || 0} Total chat messages
                  </span>
                </div>
              </div>
            ) : (
              <div style={{ color: 'var(--text-secondary)' }}>No analytics stats available yet.</div>
            )}
          </div>
        )}

        {activeTab === 'settings' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', maxWidth: '600px' }}>
            <h3>Classroom Settings & Voice Customization</h3>
            
            {settingsSuccess && (
              <div style={{ padding: '0.75rem 1rem', background: 'rgba(16,185,129,0.1)', color: 'var(--success)', borderRadius: 'var(--radius-md)', border: '1px solid var(--success)', fontSize: '0.9rem', fontWeight: 600 }}>
                {settingsSuccess}
              </div>
            )}

            <form onSubmit={handleSaveSettings} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div className="form-group">
                <label className="form-label" htmlFor="className">Class Name</label>
                <input 
                  id="className"
                  type="text" 
                  className="form-input" 
                  value={editName}
                  onChange={(e) => setEditName(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="classSubject">Subject</label>
                <input 
                  id="classSubject"
                  type="text" 
                  className="form-input" 
                  value={editSubject}
                  onChange={(e) => setEditSubject(e.target.value)}
                  placeholder="e.g. Computer Science, Physics"
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="classDesc">Description</label>
                <textarea 
                  id="classDesc"
                  className="form-input" 
                  rows="3" 
                  value={editDesc}
                  onChange={(e) => setEditDesc(e.target.value)}
                  style={{ resize: 'vertical' }}
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="voiceProfile">
                  AI Chatbot Cloned Voice Profile
                </label>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                  Choose the voice profile that sounds most like you or is preferred for this course's AI voice replies.
                </p>
                <select 
                  id="voiceProfile"
                  className="form-input"
                  value={editVoiceProfile}
                  onChange={(e) => setEditVoiceProfile(e.target.value)}
                  style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}
                >
                  <option value="en-US-JennyNeural">Female Voice (US Accent) - Jenny</option>
                  <option value="en-US-GuyNeural">Male Voice (US Accent) - Guy</option>
                  <option value="en-GB-SoniaNeural">Female Voice (UK Accent) - Sonia</option>
                  <option value="en-GB-RyanNeural">Male Voice (UK Accent) - Ryan</option>
                  <option value="en-IN-NeerjaNeural">Female Voice (India Accent) - Neerja</option>
                  <option value="en-IN-PrabhatNeural">Male Voice (India Accent) - Prabhat</option>
                </select>
              </div>

              <button 
                type="submit" 
                className="btn btn-primary" 
                style={{ alignSelf: 'flex-start', marginTop: '0.5rem', padding: '0.75rem 2rem' }}
                disabled={savingSettings}
              >
                {savingSettings ? 'Saving...' : 'Save Settings'}
              </button>
            </form>

            {/* ─── Voice Cloning Section ─── */}
            <div style={{ 
              marginTop: '2rem', 
              paddingTop: '2rem', 
              borderTop: '1px solid var(--border-color)' 
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                <div style={{ 
                  width: '36px', height: '36px', borderRadius: '50%', 
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  background: cloneStatus?.voice_cloning_active 
                    ? 'linear-gradient(135deg, rgba(16,185,129,0.2), rgba(59,130,246,0.2))' 
                    : 'rgba(255,255,255,0.05)',
                  border: `1px solid ${cloneStatus?.voice_cloning_active ? 'var(--success)' : 'var(--border-color)'}`
                }}>
                  <Mic size={18} style={{ color: cloneStatus?.voice_cloning_active ? 'var(--success)' : 'var(--text-muted)' }} />
                </div>
                <div>
                  <h3 style={{ margin: 0, fontSize: '1.1rem' }}>Lecturer Voice Cloning</h3>
                  <p style={{ margin: 0, fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    Clone your voice from lecture recordings so the AI assistant speaks like you
                  </p>
                </div>
              </div>

              {/* Status Card */}
              <div className="glass-panel" style={{ 
                padding: '1.25rem', 
                borderRadius: 'var(--radius-md)',
                border: cloneStatus?.voice_cloning_active 
                  ? '1px solid rgba(16,185,129,0.3)' 
                  : '1px solid var(--border-color)',
                background: cloneStatus?.voice_cloning_active
                  ? 'linear-gradient(135deg, rgba(16,185,129,0.05), rgba(59,130,246,0.05))'
                  : undefined
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    {cloneStatus?.voice_cloning_active ? (
                      <>
                        <Zap size={16} style={{ color: 'var(--success)' }} />
                        <span style={{ fontWeight: 700, color: 'var(--success)', fontSize: '0.9rem' }}>
                          Voice Cloning Active
                        </span>
                      </>
                    ) : cloneStatus?.has_voice_sample ? (
                      <>
                        <AlertCircle size={16} style={{ color: 'var(--warning)' }} />
                        <span style={{ fontWeight: 700, color: 'var(--warning)', fontSize: '0.9rem' }}>
                          {cloneStatus?.chatterbox_available ? 'Cloning Disabled' : 'Fish Audio Key Missing'}
                        </span>
                      </>
                    ) : (
                      <>
                        <VolumeX size={16} style={{ color: 'var(--text-muted)' }} />
                        <span style={{ fontWeight: 600, color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                          No Voice Sample Available
                        </span>
                      </>
                    )}
                  </div>

                  <span style={{ 
                    fontSize: '0.7rem', fontWeight: 600, padding: '0.2rem 0.6rem', 
                    borderRadius: '999px', textTransform: 'uppercase', letterSpacing: '0.5px',
                    background: cloneStatus?.current_mode === 'cloned' 
                      ? 'rgba(16,185,129,0.15)' : 'rgba(59,130,246,0.15)',
                    color: cloneStatus?.current_mode === 'cloned' 
                      ? 'var(--success)' : 'var(--primary)',
                  }}>
                    {cloneStatus?.current_mode === 'cloned' ? '🎙️ Cloned Voice' : '🔊 Edge TTS'}
                  </span>
                </div>

                {/* Details Grid */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginBottom: '1rem' }}>
                  <div style={{ fontSize: '0.8rem' }}>
                    <span style={{ color: 'var(--text-muted)' }}>Voice Sample: </span>
                    <span style={{ fontWeight: 600, color: cloneStatus?.has_voice_sample ? 'var(--text-primary)' : 'var(--text-muted)' }}>
                      {cloneStatus?.has_voice_sample 
                        ? `${cloneStatus.sample_filename} (${cloneStatus.sample_size_kb} KB)` 
                        : 'Not uploaded'}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.8rem' }}>
                    <span style={{ color: 'var(--text-muted)' }}>Fallback Voice: </span>
                    <span style={{ fontWeight: 600 }}>
                      {cloneStatus?.edge_tts_voice || editVoiceProfile}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.8rem' }}>
                    <span style={{ color: 'var(--text-muted)' }}>Cloning API: </span>
                    <span style={{ 
                      fontWeight: 600, 
                      color: cloneStatus?.chatterbox_available ? 'var(--success)' : 'var(--error)'
                    }}>
                      {cloneStatus?.chatterbox_available ? '✓ Configured' : '✗ API Key Missing'}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.8rem' }}>
                    <span style={{ color: 'var(--text-muted)' }}>Cloning: </span>
                    <span style={{ fontWeight: 600 }}>
                      {cloneStatus?.voice_cloning_enabled ? 'Enabled' : 'Disabled'}
                    </span>
                  </div>
                </div>

                {/* Action messages */}
                {cloneMessage && (
                  <div style={{ 
                    padding: '0.6rem 1rem', marginBottom: '0.75rem',
                    background: 'rgba(16,185,129,0.1)', color: 'var(--success)', 
                    borderRadius: 'var(--radius-sm)', fontSize: '0.85rem', fontWeight: 600,
                    border: '1px solid rgba(16,185,129,0.2)'
                  }}>
                    {cloneMessage}
                  </div>
                )}
                {cloneError && (
                  <div style={{ 
                    padding: '0.6rem 1rem', marginBottom: '0.75rem',
                    background: 'rgba(239,68,68,0.1)', color: 'var(--error)', 
                    borderRadius: 'var(--radius-sm)', fontSize: '0.85rem', fontWeight: 600,
                    border: '1px solid rgba(239,68,68,0.2)'
                  }}>
                    {cloneError}
                  </div>
                )}

                {/* Actions */}
                <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                  {/* Upload voice sample */}
                  <label className="btn btn-primary" style={{ 
                    cursor: uploadingClone ? 'not-allowed' : 'pointer', 
                    padding: '0.6rem 1.25rem',
                    opacity: uploadingClone ? 0.6 : 1,
                    display: 'flex', alignItems: 'center', gap: '0.5rem'
                  }}>
                    <Upload size={14} />
                    <span>{uploadingClone ? 'Uploading...' : (cloneStatus?.has_voice_sample ? 'Replace Voice Sample' : 'Upload Voice Sample')}</span>
                    <input 
                      type="file" 
                      style={{ display: 'none' }} 
                      accept=".wav,.mp3,.webm,.ogg,.m4a"
                      disabled={uploadingClone}
                      onChange={async (e) => {
                        const file = e.target.files[0];
                        if (!file) return;
                        setUploadingClone(true);
                        setCloneMessage('');
                        setCloneError('');
                        try {
                          const result = await uploadVoiceCloneSample(classId, file);
                          setCloneStatus(result.clone_status);
                          setCloneMessage(result.message);
                          setTimeout(() => setCloneMessage(''), 5000);
                        } catch (err) {
                          setCloneError(err.response?.data?.detail || 'Failed to upload voice sample');
                          setTimeout(() => setCloneError(''), 5000);
                        } finally {
                          setUploadingClone(false);
                          e.target.value = '';
                        }
                      }}
                    />
                  </label>

                  {/* Toggle cloning on/off */}
                  {cloneStatus?.has_voice_sample && (
                    <button 
                      className="btn btn-secondary" 
                      style={{ padding: '0.6rem 1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}
                      onClick={async () => {
                        try {
                          const result = await toggleVoiceCloning(classId);
                          setCloneStatus(result.clone_status);
                          setCloneMessage(result.message);
                          setTimeout(() => setCloneMessage(''), 3000);
                        } catch (err) {
                          setCloneError('Failed to toggle voice cloning');
                          setTimeout(() => setCloneError(''), 3000);
                        }
                      }}
                    >
                      {cloneStatus?.voice_cloning_enabled ? <VolumeX size={14} /> : <Volume2 size={14} />}
                      <span>{cloneStatus?.voice_cloning_enabled ? 'Disable Cloning' : 'Enable Cloning'}</span>
                    </button>
                  )}

                  {/* Delete voice sample */}
                  {cloneStatus?.has_voice_sample && (
                    <button 
                      className="btn btn-secondary" 
                      style={{ 
                        padding: '0.6rem 1.25rem', color: 'var(--error)',
                        display: 'flex', alignItems: 'center', gap: '0.5rem'
                      }}
                      onClick={async () => {
                        if (!window.confirm('Remove the voice clone sample? The AI will revert to Edge TTS voice.')) return;
                        try {
                          const result = await removeVoiceClone(classId);
                          setCloneStatus(result.clone_status);
                          setCloneMessage(result.message);
                          setTimeout(() => setCloneMessage(''), 5000);
                        } catch (err) {
                          setCloneError('Failed to remove voice sample');
                          setTimeout(() => setCloneError(''), 3000);
                        }
                      }}
                    >
                      <Trash2 size={14} />
                      <span>Remove Sample</span>
                    </button>
                  )}
                </div>

                {/* Help text */}
                {!cloneStatus?.has_voice_sample && (
                  <p style={{ 
                    fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.75rem',
                    lineHeight: '1.5', background: 'rgba(255,255,255,0.02)',
                    padding: '0.75rem', borderRadius: 'var(--radius-sm)',
                    border: '1px dashed var(--border-color)'
                  }}>
                    <strong>💡 How it works:</strong> Upload a clear audio sample of your voice (10-30 seconds, WAV/MP3 recommended). 
                    Alternatively, when you record and process a lecture, a voice sample is <strong>automatically extracted</strong> from 
                    the recording. The AI assistant will then use Chatterbox TTS to synthesize responses that sound like you!
                  </p>
                )}

                {!cloneStatus?.chatterbox_available && cloneStatus?.has_voice_sample && (
                  <p style={{ 
                    fontSize: '0.75rem', color: 'var(--warning)', marginTop: '0.75rem',
                    lineHeight: '1.5', background: 'rgba(245,158,11,0.05)',
                    padding: '0.75rem', borderRadius: 'var(--radius-sm)',
                    border: '1px solid rgba(245,158,11,0.2)'
                  }}>
                    <strong>⚠️ Chatterbox TTS not installed:</strong> Voice sample is ready but the cloning engine is not available. 
                    Install it on the server with: <code style={{ background: 'rgba(0,0,0,0.2)', padding: '0.15rem 0.4rem', borderRadius: '4px' }}>pip install chatterbox-tts</code>. 
                    Until then, Edge TTS will be used as fallback.
                  </p>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* New Lecture Modal */}
      {isLectureModalOpen && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel">
            <button className="modal-close" onClick={() => setIsLectureModalOpen(false)}>
              <X size={20} />
            </button>
            <h3 className="modal-title">New Lecture Session</h3>

            <form onSubmit={handleCreateLecture}>
              <div className="form-group">
                <label className="form-label" htmlFor="title">Lecture Title</label>
                <input 
                  id="title"
                  type="text" 
                  className="form-input" 
                  placeholder="Introduction to Artificial Neural Networks" 
                  value={lectureTitle}
                  onChange={(e) => setLectureTitle(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="lecDesc">Description / Syllabus Scope</label>
                <textarea 
                  id="lecDesc"
                  className="form-input" 
                  rows="3" 
                  placeholder="Today we cover activation functions, feedforward propagation, and gradient descent basics." 
                  value={lectureDesc}
                  onChange={(e) => setLectureDesc(e.target.value)}
                  style={{ resize: 'vertical' }}
                />
              </div>

              <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                <button 
                  type="button" 
                  className="btn btn-secondary" 
                  onClick={() => setIsLectureModalOpen(false)}
                  style={{ flex: 1 }}
                >
                  Cancel
                </button>
                <button 
                  type="submit" 
                  className="btn btn-primary" 
                  disabled={creatingLecture}
                  style={{ flex: 1 }}
                >
                  {creatingLecture ? 'Creating...' : 'Start Session'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
      {/* Go Live Modal */}
      {isLiveModalOpen && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel">
            <button className="modal-close" onClick={() => setIsLiveModalOpen(false)}>
              <X size={20} />
            </button>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
              <Radio size={20} style={{ color: '#ef4444' }} />
              <h3 className="modal-title" style={{ margin: 0 }}>Start Live Online Class</h3>
            </div>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
              Launch an interactive WebRTC video conference. When you end the session, your lecture is automatically converted to AI notes and indexed for student Q&A.
            </p>

            <form onSubmit={handleStartLive}>
              <div className="form-group">
                <label className="form-label" htmlFor="liveTitle">Live Class Title</label>
                <input 
                  id="liveTitle"
                  type="text" 
                  className="form-input" 
                  placeholder="e.g. Live Q&A and Deep Learning Architectures" 
                  value={liveTitle}
                  onChange={(e) => setLiveTitle(e.target.value)}
                  required
                />
              </div>

              <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                <button 
                  type="button" 
                  className="btn btn-secondary" 
                  onClick={() => setIsLiveModalOpen(false)}
                  style={{ flex: 1 }}
                >
                  Cancel
                </button>
                <button 
                  type="submit" 
                  className="btn" 
                  disabled={startingLive}
                  style={{ 
                    flex: 1, 
                    background: 'linear-gradient(135deg, #ef4444, #f97316)', 
                    color: '#fff',
                    fontWeight: 600
                  }}
                >
                  {startingLive ? 'Starting...' : 'Launch Live Class'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default ClassDetail;
