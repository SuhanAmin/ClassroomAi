import client from './client';

export const getClasses = async () => {
  const response = await client.get('/classes');
  return response.data;
};

export const getClassById = async (classId) => {
  const response = await client.get(`/classes/${classId}`);
  return response.data;
};

export const createClass = async (name, description, subject) => {
  const response = await client.post('/classes', { name, description, subject });
  return response.data;
};

export const joinClass = async (inviteCode) => {
  const response = await client.post('/classes/join', { invite_code: inviteCode });
  return response.data;
};

export const getMembers = async (classId, status = null) => {
  const params = status ? { status } : {};
  const response = await client.get(`/classes/${classId}/members`, { params });
  return response.data;
};

export const approveMember = async (classId, memberId) => {
  const response = await client.put(`/classes/${classId}/members/${memberId}`, { status: 'approved' });
  return response.data;
};

export const rejectMember = async (classId, memberId) => {
  const response = await client.put(`/classes/${classId}/members/${memberId}`, { status: 'rejected' });
  return response.data;
};

export const generateInvite = async (classId) => {
  const response = await client.post(`/classes/${classId}/invite`);
  return response.data;
};

export const getAnalytics = async (classId) => {
  const response = await client.get(`/classes/${classId}/analytics`);
  return response.data;
};

export const updateClass = async (classId, { name, description, subject, voice_profile }) => {
  const response = await client.put(`/classes/${classId}`, { name, description, subject, voice_profile });
  return response.data;
};

// ─── Voice Clone APIs ──────────────────────────────────────────────────────

export const getVoiceCloneStatus = async (classId) => {
  const response = await client.get(`/classes/${classId}/voice-clone/status`);
  return response.data;
};

export const uploadVoiceCloneSample = async (classId, audioFile) => {
  const formData = new FormData();
  formData.append('file', audioFile);
  const response = await client.post(`/classes/${classId}/voice-clone`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const removeVoiceClone = async (classId) => {
  const response = await client.delete(`/classes/${classId}/voice-clone`);
  return response.data;
};

export const toggleVoiceCloning = async (classId) => {
  const response = await client.post(`/classes/${classId}/voice-clone/toggle`);
  return response.data;
};

