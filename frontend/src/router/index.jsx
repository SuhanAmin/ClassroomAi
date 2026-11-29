import React from 'react';
import { createBrowserRouter, RouterProvider, Navigate } from 'react-router-dom';
import ProtectedRoute from './ProtectedRoute';
import DashboardLayout from '../layouts/DashboardLayout';
import Login from '../pages/auth/Login';
import Register from '../pages/auth/Register';
import DashboardDispatcher from '../pages/DashboardDispatcher';
import LecturerClassDetail from '../pages/lecturer/ClassDetail';
import StudentClassView from '../pages/student/ClassView';
import LecturerLectureView from '../pages/lecturer/LectureView';
import StudentLectureView from '../pages/student/LectureView';
import ChatPage from '../pages/student/ChatPage';
import LiveRoom from '../pages/live/LiveRoom';

const router = createBrowserRouter([
  {
    path: '/login',
    element: <Login />,
  },
  {
    path: '/register',
    element: <Register />,
  },
  {
    path: '/',
    element: (
      <ProtectedRoute>
        <DashboardLayout />
      </ProtectedRoute>
    ),
    children: [
      {
        path: '',
        element: <DashboardDispatcher />,
      },
      // Lecturer routes
      {
        path: 'lecturer/classes/:classId',
        element: (
          <ProtectedRoute allowedRoles={['lecturer']}>
            <LecturerClassDetail />
          </ProtectedRoute>
        ),
      },
      {
        path: 'lecturer/lectures/:lectureId',
        element: (
          <ProtectedRoute allowedRoles={['lecturer']}>
            <LecturerLectureView />
          </ProtectedRoute>
        ),
      },
      // Student routes
      {
        path: 'student/classes/:classId',
        element: (
          <ProtectedRoute allowedRoles={['student']}>
            <StudentClassView />
          </ProtectedRoute>
        ),
      },
      {
        path: 'student/lectures/:lectureId',
        element: (
          <ProtectedRoute allowedRoles={['student']}>
            <StudentLectureView />
          </ProtectedRoute>
        ),
      },
      {
        path: 'classes/:classId/chat',
        element: (
          <ProtectedRoute>
            <ChatPage />
          </ProtectedRoute>
        ),
      },
      {
        path: 'live/:sessionId',
        element: (
          <ProtectedRoute>
            <LiveRoom />
          </ProtectedRoute>
        ),
      },
    ],
  },
  {
    path: '*',
    element: <Navigate to="/" replace />,
  },
]);

export default router;
