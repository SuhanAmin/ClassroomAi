import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getLectureById } from '../../api/lectures';
import { getNotes, getPdfUrl } from '../../api/notes';
import { 
  BookOpen, 
  HelpCircle, 
  Lightbulb, 
  Download, 
  ArrowLeft,
  CheckCircle2,
  Sparkles,
  Award
} from 'lucide-react';

const StudentLectureView = () => {
  const { lectureId } = useParams();
  const navigate = useNavigate();

  const [lecture, setLecture] = useState(null);
  const [notes, setNotes] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('summary');
  
  // Quiz score tracker
  const [selectedAnswers, setSelectedAnswers] = useState({});
  const [showResults, setShowResults] = useState(false);

  useEffect(() => {
    const fetchLectureAndNotes = async () => {
      try {
        const lec = await getLectureById(lectureId);
        setLecture(lec);

        const notesData = await getNotes(lectureId);
        setNotes(notesData);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchLectureAndNotes();
  }, [lectureId]);

  const handleOptionChange = (qIndex, optionLetter) => {
    if (showResults) return;
    setSelectedAnswers({
      ...selectedAnswers,
      [qIndex]: optionLetter,
    });
  };

  const getQuizScore = () => {
    let score = 0;
    notes?.quiz_questions?.forEach((q, idx) => {
      if (selectedAnswers[idx] === q.correct_answer) {
        score++;
      }
    });
    return score;
  };

  if (loading) {
    return <div style={{ padding: '3rem', textAlign: 'center' }}>Loading study guide...</div>;
  }

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Back button */}
      <div>
        <button className="btn btn-secondary" onClick={() => navigate(`/student/classes/${lecture?.class_id}`)}>
          <ArrowLeft size={16} />
          <span>Back to Course</span>
        </button>
      </div>

      {/* Header Banner */}
      <div className="glass-panel" style={{ padding: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h2>{lecture?.title}</h2>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.25rem' }}>{lecture?.description}</p>
        </div>
        <div>
          <a href={getPdfUrl(lectureId)} target="_blank" rel="noopener noreferrer" className="btn btn-primary" style={{ background: 'linear-gradient(135deg, var(--primary), var(--accent))' }}>
            <Download size={16} />
            <span>Download Study Guide (PDF)</span>
          </a>
        </div>
      </div>

      {/* Tab Selectors */}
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
          Study Notes
        </button>
        <button 
          className={`btn ${activeTab === 'concepts' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('concepts')}
          style={{ background: activeTab === 'concepts' ? '' : 'transparent', border: 'none' }}
        >
          <Lightbulb size={16} />
          Key Vocabulary
        </button>
        <button 
          className={`btn ${activeTab === 'quiz' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveTab('quiz')}
          style={{ background: activeTab === 'quiz' ? '' : 'transparent', border: 'none' }}
        >
          <HelpCircle size={16} />
          Interactive Quiz
        </button>
      </div>

      {/* Tab content panels */}
      <div className="glass-panel" style={{ padding: '2rem' }}>
        {activeTab === 'summary' && (
          <div style={{ lineHeight: 1.7 }}>
            <h3 style={{ marginBottom: '1rem' }}>Lecture Summary</h3>
            <p style={{ whiteSpace: 'pre-wrap', color: 'var(--text-primary)' }}>{notes?.summary || 'No summary available.'}</p>
          </div>
        )}

        {activeTab === 'structured' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            <h3>Detailed Course Outline</h3>
            {notes?.structured_notes?.length === 0 ? (
              <p style={{ color: 'var(--text-secondary)' }}>No outline notes available.</p>
            ) : (
              notes?.structured_notes?.map((section, idx) => (
                <div key={idx} style={{ borderBottom: idx !== notes.structured_notes.length - 1 ? '1px solid var(--border-color)' : '', paddingBottom: '1.5rem' }}>
                  <h4 style={{ color: 'var(--primary)', fontSize: '1.2rem', marginBottom: '0.5rem' }}>{section.heading}</h4>
                  <p style={{ color: 'var(--text-primary)', whiteSpace: 'pre-wrap', marginBottom: '0.75rem' }}>{section.content}</p>
                  {section.bullet_points?.length > 0 && (
                    <ul style={{ paddingLeft: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                      {section.bullet_points.map((pt, pIdx) => (
                        <li key={pIdx} style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>{pt}</li>
                      ))}
                    </ul>
                  )}
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === 'concepts' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <h3>Key Concepts & Formulas</h3>
            {notes?.key_concepts?.length === 0 ? (
              <p style={{ color: 'var(--text-secondary)' }}>No concepts highlighted.</p>
            ) : (
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '1.5rem' }}>
                {notes?.key_concepts?.map((concept, idx) => (
                  <div key={idx} className="glass-panel" style={{ padding: '1.25rem', background: 'rgba(255,255,255,0.01)' }}>
                    <span style={{ fontWeight: 700, color: 'var(--accent)', fontSize: '1.1rem' }}>{concept.term}</span>
                    <p style={{ color: 'var(--text-primary)', fontSize: '0.9rem', marginTop: '0.5rem' }}>{concept.definition}</p>
                    {concept.importance && (
                      <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', fontStyle: 'italic', marginTop: '0.75rem', borderTop: '1px solid var(--border-color)', paddingTop: '0.5rem' }}>
                        Importance: {concept.importance}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'quiz' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3>Understanding Check Quiz</h3>
              {showResults && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', background: 'var(--primary-glow)', padding: '0.5rem 1rem', borderRadius: 'var(--radius-md)' }}>
                  <Award size={18} style={{ color: 'var(--primary)' }} />
                  <span style={{ fontWeight: 700 }}>
                    Score: {getQuizScore()} / {notes?.quiz_questions?.length}
                  </span>
                </div>
              )}
            </div>

            {notes?.quiz_questions?.length === 0 ? (
              <p style={{ color: 'var(--text-secondary)' }}>No quiz questions generated.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
                {notes?.quiz_questions?.map((quiz, qIdx) => (
                  <div key={qIdx} className="glass-panel" style={{ padding: '1.5rem', background: 'rgba(255,255,255,0.01)' }}>
                    <span style={{ fontWeight: 600, display: 'block', marginBottom: '1rem' }}>
                      Q{qIdx + 1}. {quiz.question}
                    </span>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                      {quiz.options?.map((opt, oIdx) => {
                        const letter = opt.trim().charAt(0);
                        const isSelected = selectedAnswers[qIdx] === letter;
                        const isCorrect = quiz.correct_answer === letter;
                        
                        let optStyle = {
                          padding: '0.75rem 1rem',
                          borderRadius: 'var(--radius-md)',
                          border: '1px solid var(--border-color)',
                          cursor: 'pointer',
                          transition: 'all var(--transition-fast)',
                        };

                        if (isSelected) {
                          optStyle.background = 'var(--primary-glow)';
                          optStyle.borderColor = 'var(--primary)';
                        }

                        if (showResults) {
                          if (isCorrect) {
                            optStyle.background = 'rgba(16, 185, 129, 0.15)';
                            optStyle.borderColor = 'var(--success)';
                          } else if (isSelected) {
                            optStyle.background = 'rgba(239, 68, 68, 0.15)';
                            optStyle.borderColor = 'var(--error)';
                          }
                        }

                        return (
                          <div 
                            key={oIdx} 
                            style={optStyle}
                            onClick={() => handleOptionChange(qIdx, letter)}
                          >
                            {opt}
                          </div>
                        );
                      })}
                    </div>

                    {showResults && (
                      <div style={{ marginTop: '1rem', background: 'rgba(255,255,255,0.02)', padding: '0.75rem 1rem', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem', borderLeft: '3px solid var(--accent)' }}>
                        <span style={{ fontWeight: 700, color: 'var(--accent)', display: 'block', marginBottom: '0.25rem' }}>Explanation:</span>
                        <span style={{ color: 'var(--text-secondary)' }}>{quiz.explanation}</span>
                      </div>
                    )}
                  </div>
                ))}

                {!showResults && (
                  <button 
                    className="btn btn-primary" 
                    onClick={() => setShowResults(true)}
                    disabled={Object.keys(selectedAnswers).length < (notes?.quiz_questions?.length || 0)}
                  >
                    Submit Answers & Show Explanations
                  </button>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default StudentLectureView;
