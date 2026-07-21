export type PageMetadata = {
  canonical_url?: string;
  description?: string;
  keywords?: string;
};

export type PagePayload = {
  url: string;
  title: string;
  html: string;
  text: string;
  created_at: string;
  metadata: PageMetadata;
};

export type SavePageResponse = {
  success: boolean;
  page_id: number;
  page_version_id: number;
  markdown_path: string;
  json_path: string;
};

export type SaveResult = {
  success: boolean;
  page_id?: number;
  page_version_id?: number;
  markdown_path?: string;
  json_path?: string;
  error?: string;
};

export type BackendHealthResponse = {
  ok: boolean;
  service: string;
};
