import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const analyzeQuery = async (queryText, userId = null) => {
  try {
    const response = await api.post('/analyze', {
      query: queryText,
      user_id: userId,
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
};

export const getQueryHistory = async (userId, limit = 10) => {
  try {
    const response = await api.get('/history', {
      params: { user_id: userId, limit },
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
};

export const getKnowledge = async (category = null, search = null) => {
  try {
    const response = await api.get('/knowledge', {
      params: { category, search },
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
};

export const addKnowledge = async (knowledgeData) => {
  try {
    const response = await api.post('/knowledge', knowledgeData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
};

export default api;
