export interface Conversion {
  id: string;
  filename: string;
  original_format: string;
  target_format: string;
  status: 'pending' | 'queued' | 'processing' | 'completed' | 'error';
  progress: number;
  file_size: number | null;
  download_url: string | null;
  error_message: string | null;
  created_at: string;
  completed_at: string | null;
}

export interface FormatInfo {
  extension: string;
  name: string;
  can_convert_from: string[];
  can_convert_to: string[];
}

export interface ConversionListResponse {
  conversions: Conversion[];
  total: number;
}

export interface FormatsResponse {
  formats: FormatInfo[];
}

export interface Toast {
  id: string;
  type: 'success' | 'error';
  message: string;
}
