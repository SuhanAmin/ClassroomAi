import client from './client';

export const getDocuments = async (classId) => {
  const response = await client.get(`/classes/${classId}/documents`);
  return response.data;
};

export const uploadDocument = async (classId, file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await client.post(`/classes/${classId}/documents`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const getDownloadUrl = (documentId) => {
  const token = localStorage.getItem('access_token');
  const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
  return `${baseUrl}/documents/${documentId}/download?token=${token}`;
};
