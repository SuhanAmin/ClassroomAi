import client from './client';

export const startLiveSession = async (classId, title) => {
  const response = await client.post(`/classes/${classId}/live`, { title });
  return response.data;
};

export const getActiveLiveSession = async (classId) => {
  const response = await client.get(`/classes/${classId}/live/active`);
  return response.data;
};

export const joinLiveSession = async (sessionId) => {
  const response = await client.post(`/live/${sessionId}/join`);
  return response.data;
};

export const endLiveSession = async (sessionId) => {
  const response = await client.post(`/live/${sessionId}/end`);
  return response.data;
};

export const uploadLiveRecording = async (sessionId, file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await client.post(`/live/${sessionId}/upload-recording`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};
