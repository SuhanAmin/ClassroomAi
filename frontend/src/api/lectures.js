import client from './client';

export const getLectures = async (classId) => {
  const response = await client.get(`/classes/${classId}/lectures`);
  return response.data;
};

export const createLecture = async (classId, title, description) => {
  const response = await client.post(`/classes/${classId}/lectures`, { title, description });
  return response.data;
};

export const getLectureById = async (lectureId) => {
  const response = await client.get(`/lectures/${lectureId}`);
  return response.data;
};

export const getLectureStatus = async (lectureId) => {
  const response = await client.get(`/lectures/${lectureId}/status`);
  return response.data;
};

export const uploadAudio = async (lectureId, file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await client.post(`/lectures/${lectureId}/upload-audio`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};
