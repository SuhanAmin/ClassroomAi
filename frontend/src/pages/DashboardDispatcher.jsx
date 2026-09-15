import React from 'react';
import { useAuth } from '../hooks/useAuth';
import LecturerDashboard from './lecturer/Dashboard';
import StudentDashboard from './student/Dashboard';

const DashboardDispatcher = () => {
  const { user } = useAuth();

  if (user?.role === 'lecturer') {
    return <LecturerDashboard />;
  }

  return <StudentDashboard />;
};

export default DashboardDispatcher;
