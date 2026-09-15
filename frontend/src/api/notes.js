import client from './client';

export const getNotes = async (lectureId) => {
  const response = await client.get(`/lectures/${lectureId}/notes`);
  return response.data;
};

export const updateNotes = async (lectureId, notesData) => {
  const response = await client.put(`/lectures/${lectureId}/notes`, notesData);
  return response.data;
};

export const publishNotes = async (lectureId) => {
  const response = await client.post(`/lectures/${lectureId}/notes/publish`);
  return response.data;
};

export const getPdfUrl = (lectureId) => {
  const token = localStorage.getItem('access_token');
  const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
  return `${baseUrl}/lectures/${lectureId}/notes/pdf?token=${token}`;
};
