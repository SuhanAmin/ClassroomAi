import React, { useContext } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { ThemeContext } from '../context/ThemeContext';
import { 
  BookOpen, 
  LogOut, 
  Sun, 
  Moon, 
  User as UserIcon,
  Shield,
  GraduationCap
} from 'lucide-react';
import './layout.css';

const Sidebar = () => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useContext(ThemeContext);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <aside className="sidebar glass-panel">
      <div className="sidebar-brand" onClick={() => navigate('/')}>
        <GraduationCap className="brand-icon" />
        <span className="brand-text gradient-text">LIP</span>
      </div>

      <div className="user-profile-section">
        <div className="profile-avatar">
          {user?.full_name?.charAt(0).toUpperCase() || 'U'}
        </div>
        <div className="profile-info">
          <span className="profile-name">{user?.full_name}</span>
          <span className="profile-role">{user?.role}</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        <NavLink 
          to="/" 
          className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
          end
        >
          <BookOpen size={18} />
          <span>My Classes</span>
        </NavLink>
      </nav>

      <div className="sidebar-footer">
        <button className="theme-toggle-btn" onClick={toggleTheme} title="Toggle Theme">
          {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          <span>{theme === 'dark' ? 'Light Mode' : 'Dark Mode'}</span>
        </button>

        <button className="logout-btn" onClick={handleLogout}>
          <LogOut size={18} />
          <span>Logout</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
