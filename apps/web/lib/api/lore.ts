import { apiClient } from './client';
import type { LoreEntry, LoreType } from '@/types/api';

export interface LoreEntryWithFacts extends LoreEntry {
  fact_count: number;
}

export interface CreateLoreData {
  name: string;
  lore_type: LoreType;
  description?: string;
  content?: string;
  tags?: string;
}

export interface UpdateLoreData {
  name?: string;
  description?: string;
  content?: string;
  tags?: string;
}

export async function listLore(
  projectId: string,
  params?: {
    lore_type?: LoreType;
    tag?: string;
    search?: string;
  }
): Promise<LoreEntryWithFacts[]> {
  const searchParams = new URLSearchParams();
  if (params?.lore_type) searchParams.set('lore_type', params.lore_type);
  if (params?.tag) searchParams.set('tag', params.tag);
  if (params?.search) searchParams.set('search', params.search);

  const query = searchParams.toString();
  return apiClient.get<LoreEntryWithFacts[]>(
    `/api/projects/${projectId}/lore${query ? `?${query}` : ''}`
  );
}

export async function getLore(loreId: string): Promise<LoreEntryWithFacts> {
  return apiClient.get<LoreEntryWithFacts>(`/api/lore/${loreId}`);
}

export async function createLore(
  projectId: string,
  data: CreateLoreData
): Promise<LoreEntry> {
  return apiClient.post<LoreEntry>(`/api/projects/${projectId}/lore`, data);
}

export async function updateLore(
  loreId: string,
  data: UpdateLoreData
): Promise<LoreEntry> {
  return apiClient.put<LoreEntry>(`/api/lore/${loreId}`, data);
}

export async function deleteLore(loreId: string): Promise<void> {
  return apiClient.delete(`/api/lore/${loreId}`);
}

export async function getLoreTypeStats(
  projectId: string
): Promise<Record<string, number>> {
  return apiClient.get<Record<string, number>>(
    `/api/projects/${projectId}/lore/types`
  );
}

export const LORE_TYPE_LABELS: Record<LoreType, string> = {
  character: 'Character',
  location: 'Location',
  faction: 'Faction',
  species: 'Species',
  item: 'Item',
  magic_rule: 'Magic Rule',
  timeline_event: 'Timeline Event',
  glossary: 'Glossary',
  plot_rule: 'Plot Rule',
  theme: 'Theme',
};

export const LORE_TYPE_ICONS: Record<LoreType, string> = {
  character: 'User',
  location: 'MapPin',
  faction: 'Users',
  species: 'Dna',
  item: 'Package',
  magic_rule: 'Sparkles',
  timeline_event: 'Clock',
  glossary: 'Book',
  plot_rule: 'GitBranch',
  theme: 'Palette',
};
