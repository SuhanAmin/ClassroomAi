import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getClasses, joinClass } from '../../api/classes';
import { Plus, Users, BookOpen, ChevronRight, X, Sparkles } from 'lucide-react';
import './student.css';

const StudentDashboard = () => {
  const [classes, setClasses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [inviteCode, setInviteCode] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState('');

  const navigate = useNavigate();

  const fetchClasses = async () => {
    try {
      const data = await getClasses();
      setClasses(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchClasses();
  }, []);

  const handleJoinClass = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setSubmitting(true);

    try {
      await joinClass(inviteCode);
      setMessage('Join request submitted. Awaiting approval by the lecturer.');
      setInviteCode('');
      setTimeout(() => {
        setIsModalOpen(false);
        setMessage('');
        fetchClasses();
      }, 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to join class. Please verify the code.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="animate-fade-in">
      <div className="dashboard-header">
        <div className="dashboard-title">
          <h2>Student Dashboard</h2>
          <p>Access your enrolled classes, study notes, and chat with AI RAG chatbots</p>
        </div>

        <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>
          <Plus size={18} />
          <span>Join Class</span>
        </button>
      </div>

      {loading ? (
        <div style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-secondary)' }}>
          Loading classes...
        </div>
      ) : classes.length === 0 ? (
        <div className="glass-panel" style={{ padding: '4rem 2rem', textAlign: 'center', maxWidth: '600px', margin: '2rem auto' }}>
          <Sparkles size={48} style={{ color: 'var(--primary)', marginBottom: '1rem', opacity: 0.8 }} />
          <h3>No Classes Joined Yet</h3>
          <p style={{ color: 'var(--text-secondary)', margin: '0.5rem 0 1.5rem 0' }}>
            Get started by entering an invite code provided by your lecturer.
          </p>
          <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>
            Join a Class
          </button>
        </div>
      ) : (
        <div className="student-classes-grid">
          {classes.map((cls) => (
            <div
              key={cls.id}
              className="student-class-card glass-panel"
              onClick={() => navigate(`/student/classes/${cls.id}`)}
            >
              <div className="student-class-header">
                {cls.subject && <span className="student-class-subject">{cls.subject}</span>}
              </div>
              <div className="student-class-body">
                <h4 className="student-class-name">{cls.name}</h4>
                <p className="student-class-desc">{cls.description}</p>
              </div>
              <div className="student-class-footer">
                <div className="class-stats">
                  <div className="stat-item">
                    <BookOpen size={14} />
                    <span>{cls.lecture_count} Lectures</span>
                  </div>
                </div>
                <ChevronRight size={16} />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Join Class Modal */}
      {isModalOpen && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel">
            <button className="modal-close" onClick={() => setIsModalOpen(false)}>
              <X size={20} />
            </button>
            <h3 className="modal-title">Join Class</h3>
            <p className="join-modal-desc">Enter the invite code shared by your lecturer to join their private class.</p>

            {error && <div className="error-message" style={{ marginBottom: '1rem' }}>{error}</div>}
            {message && <div className="btn-primary" style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', marginBottom: '1rem', background: 'var(--success)' }}>{message}</div>}

            <form onSubmit={handleJoinClass}>
              <div className="form-group">
                <label className="form-label" htmlFor="inviteCode">Invite Code</label>
                <input
                  id="inviteCode"
                  type="text"
                  className="form-input"
                  placeholder="e.g. A1B2C3D4"
                  value={inviteCode}
                  onChange={(e) => setInviteCode(e.target.value.toUpperCase())}
                  required
                />
              </div>

              <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setIsModalOpen(false)}
                  style={{ flex: 1 }}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={submitting}
                  style={{ flex: 1 }}
                >
                  {submitting ? 'Submitting...' : 'Join Class'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default StudentDashboard;
