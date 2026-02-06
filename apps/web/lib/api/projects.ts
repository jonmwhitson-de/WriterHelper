import { apiClient } from './client';
import type { Project } from '@/types/api';

export interface CreateProjectData {
  name: string;
  description?: string;
  genre?: string;
  target_word_count?: number;
}

export interface UpdateProjectData {
  name?: string;
  description?: string;
  genre?: string;
  target_word_count?: number;
}

export interface ProjectStats {
  id: string;
  name: string;
  document_count: number;
  lore_count: number;
  total_word_count: number;
}

export async function listProjects(): Promise<Project[]> {
  return apiClient.get<Project[]>('/api/projects');
}

export async function getProject(id: string): Promise<Project> {
  return apiClient.get<Project>(`/api/projects/${id}`);
}

export async function createProject(data: CreateProjectData): Promise<Project> {
  return apiClient.post<Project>('/api/projects', data);
}

export async function updateProject(
  id: string,
  data: UpdateProjectData
): Promise<Project> {
  return apiClient.put<Project>(`/api/projects/${id}`, data);
}

export async function deleteProject(id: string): Promise<void> {
  return apiClient.delete(`/api/projects/${id}`);
}

export async function getProjectStats(id: string): Promise<ProjectStats> {
  return apiClient.get<ProjectStats>(`/api/projects/${id}/stats`);
}
