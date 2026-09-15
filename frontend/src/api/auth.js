import client from './client';

export const loginUser = async (email, password) => {
  const response = await client.post('/auth/login', { email, password });
  return response.data;
};

export const registerUser = async (email, password, fullName, role) => {
  const response = await client.post('/auth/register', {
    email,
    password,
    full_name: fullName,
    role,
  });
  return response.data;
};

export const getMe = async () => {
  const response = await client.get('/auth/me');
  return response.data;
};
