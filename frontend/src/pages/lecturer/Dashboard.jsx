import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getClasses, createClass } from '../../api/classes';
import { Plus, Users, BookOpen, ChevronRight, X } from 'lucide-react';
import './lecturer.css';

const LecturerDashboard = () => {
  const [classes, setClasses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  
  // Form states
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [subject, setSubject] = useState('');
  const [formError, setFormError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const navigate = useNavigate();

  const fetchClasses = async () => {
    try {
      const data = await getClasses();
      setClasses(data);
    } catch (error) {
      console.error('Failed to fetch classes', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchClasses();
  }, []);

  const handleCreateClass = async (e) => {
    e.preventDefault();
    setFormError('');
    setSubmitting(true);

    try {
      await createClass(name, description, subject);
      setIsModalOpen(false);
      setName('');
      setDescription('');
      setSubject('');
      fetchClasses();
    } catch (err) {
      setFormError(err.response?.data?.detail || 'Failed to create class');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="animate-fade-in">
      <div className="dashboard-header">
        <div className="dashboard-title">
          <h2>Lecturer Dashboard</h2>
          <p>Create and manage your private classroom sessions</p>
        </div>
        
        <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>
          <Plus size={18} />
          <span>Create Class</span>
        </button>
      </div>

      {loading ? (
        <div style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-secondary)' }}>
          Loading classes...
        </div>
      ) : classes.length === 0 ? (
        <div className="glass-panel" style={{ padding: '4rem 2rem', textAlign: 'center', maxWidth: '600px', margin: '2rem auto' }}>
          <BookOpen size={48} style={{ color: 'var(--primary)', marginBottom: '1rem', opacity: 0.7 }} />
          <h3>No Classes Created Yet</h3>
          <p style={{ color: 'var(--text-secondary)', margin: '0.5rem 0 1.5rem 0' }}>
            Get started by creating your first private class session.
          </p>
          <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>
            Create First Class
          </button>
        </div>
      ) : (
        <div className="classes-grid">
          {classes.map((cls) => (
            <div 
              key={cls.id} 
              className="class-card glass-panel"
              onClick={() => navigate(`/lecturer/classes/${cls.id}`)}
            >
              <div className="class-card-header">
                {cls.subject && <span className="class-subject">{cls.subject}</span>}
              </div>
              <div className="class-card-body">
                <h4 className="class-name">{cls.name}</h4>
                <p className="class-desc">{cls.description}</p>
              </div>
              <div className="class-card-footer">
                <div className="class-stats">
                  <div className="stat-item">
                    <Users size={14} />
                    <span>{cls.member_count} Students</span>
                  </div>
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

      {/* Create Class Modal */}
      {isModalOpen && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel">
            <button className="modal-close" onClick={() => setIsModalOpen(false)}>
              <X size={20} />
            </button>
            <h3 className="modal-title">Create New Class</h3>
            
            {formError && <div className="error-message" style={{ marginBottom: '1rem' }}>{formError}</div>}
            
            <form onSubmit={handleCreateClass}>
              <div className="form-group">
                <label className="form-label" htmlFor="className">Class Name</label>
                <input
                  id="className"
                  type="text"
                  className="form-input"
                  placeholder="Advanced AI & Deep Learning"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="subject">Subject / Department</label>
                <input
                  id="subject"
                  type="text"
                  className="form-input"
                  placeholder="Computer Science"
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="desc">Description</label>
                <textarea
                  id="desc"
                  className="form-input"
                  rows="3"
                  placeholder="Course syllabus, schedules, topics covered..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  style={{ resize: 'vertical' }}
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
                  {submitting ? 'Creating...' : 'Create Class'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default LecturerDashboard;
