import client from './client';

export const createChatSession = async (classId, title) => {
  const response = await client.post(`/classes/${classId}/chat`, { title });
  return response.data;
};

export const getChatSessions = async (classId) => {
  const response = await client.get(`/classes/${classId}/chat/sessions`);
  return response.data;
};

export const sendMessage = async (sessionId, content) => {
  const response = await client.post(`/chat/${sessionId}/message`, { content });
  return response.data;
};

export const getChatHistory = async (sessionId) => {
  const response = await client.get(`/chat/${sessionId}/history`);
  return response.data;
};

export const sendVoiceMessage = async (sessionId, audioBlob) => {
  const formData = new FormData();
  formData.append('file', audioBlob, 'voice_command.webm');
  const response = await client.post(`/chat/${sessionId}/message/voice`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

