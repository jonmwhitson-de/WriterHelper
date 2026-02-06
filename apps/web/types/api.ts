// API Response Types

export interface Project {
  id: string;
  name: string;
  description?: string;
  genre?: string;
  target_word_count?: number;
  created_at: string;
  updated_at: string;
}

export interface Document {
  id: string;
  project_id: string;
  title: string;
  content: string;
  content_plain: string;
  word_count: number;
  parent_id?: string;
  sort_order: number;
  is_folder: boolean;
  created_at: string;
  updated_at: string;
}

export type LoreType =
  | 'character'
  | 'location'
  | 'faction'
  | 'species'
  | 'item'
  | 'magic_rule'
  | 'timeline_event'
  | 'glossary'
  | 'plot_rule'
  | 'theme';

export interface LoreEntry {
  id: string;
  project_id: string;
  name: string;
  lore_type: LoreType;
  description: string;
  content: string;
  metadata_json?: string;
  tags?: string;
  created_at: string;
  updated_at: string;
}

export interface LoreFact {
  id: string;
  lore_entry_id: string;
  fact_text: string;
  fact_type: string;
  subject?: string;
  confidence: number;
  source_excerpt?: string;
  created_at: string;
}

export interface AppSettings {
  id: number;
  active_provider: 'vllm' | 'xai' | 'hybrid';
  vllm_endpoint: string;
  xai_api_key?: string;
  xai_model: string;
  hybrid_fallback_enabled: boolean;
  cloud_consent_given: boolean;
  embedding_model: string;
  chunk_size: number;
  chunk_overlap: number;
  retrieval_top_k: number;
}

// AI Assist Request/Response Types

export interface AIAssistRequest {
  project_id: string;
  document_id?: string;
  selected_text?: string;
  context_before?: string;
  context_after?: string;
  cursor_position?: number;
  instructions?: string;
  include_lore?: boolean;
  lore_types?: LoreType[];
}

export interface SSEEvent {
  event: 'token' | 'done' | 'error' | 'fact';
  data: {
    content?: string;
    finish_reason?: string;
    error?: string;
    usage?: {
      prompt_tokens: number;
      completion_tokens: number;
    };
  };
}

// Health Check

export interface HealthCheck {
  status: 'healthy' | 'degraded';
  checks: {
    api: string;
    database: string;
    vllm: string;
    embeddings: string;
  };
  provider_mode: 'local_only' | 'hybrid';
}
