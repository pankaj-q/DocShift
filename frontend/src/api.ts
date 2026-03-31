import axios from 'axios';
import type { Conversion, ConversionListResponse, FormatsResponse } from './types';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
});

export const apiService = {
  async getFormats(): Promise<FormatsResponse> {
    const response = await api.get<FormatsResponse>('/formats');
    return response.data;
  },

  async getConversions(limit = 50, offset = 0): Promise<ConversionListResponse> {
    const response = await api.get<ConversionListResponse>('/conversions', {
      params: { limit, offset },
    });
    return response.data;
  },

  async getConversion(id: string): Promise<Conversion> {
    const response = await api.get<Conversion>(`/conversions/${id}`);
    return response.data;
  },

  async uploadFile(file: File, targetFormat: string): Promise<Conversion> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('target_format', targetFormat);
    
    const response = await api.post<Conversion>('/convert', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async deleteConversion(id: string): Promise<void> {
    await api.delete(`/conversions/${id}`);
  },

  getDownloadUrl(id: string): string {
    return `/api/v1/download/${id}`;
  },

  async checkHealth(): Promise<boolean> {
    try {
      await api.get('/health');
      return true;
    } catch {
      return false;
    }
  },
};

export default apiService;
