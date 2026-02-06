import { apiClient } from './client';
import type { Document } from '@/types/api';

export interface DocumentTreeNode {
  id: string;
  title: string;
  is_folder: boolean;
  sort_order: number;
  word_count: number;
  children: DocumentTreeNode[];
}

export interface CreateDocumentData {
  title: string;
  content?: string;
  parent_id?: string;
  is_folder?: boolean;
}

export interface UpdateDocumentData {
  title?: string;
  content?: string;
  parent_id?: string;
  sort_order?: number;
  is_folder?: boolean;
}

export interface PatchDocumentData {
  content?: string;
  title?: string;
}

export interface ReorderDocumentData {
  parent_id?: string;
  sort_order: number;
}

export async function listDocuments(
  projectId: string
): Promise<DocumentTreeNode[]> {
  return apiClient.get<DocumentTreeNode[]>(
    `/api/projects/${projectId}/documents`
  );
}

export async function getDocument(
  projectId: string,
  documentId: string
): Promise<Document> {
  return apiClient.get<Document>(
    `/api/projects/${projectId}/documents/${documentId}`
  );
}

export async function createDocument(
  projectId: string,
  data: CreateDocumentData
): Promise<Document> {
  return apiClient.post<Document>(
    `/api/projects/${projectId}/documents`,
    data
  );
}

export async function updateDocument(
  projectId: string,
  documentId: string,
  data: UpdateDocumentData
): Promise<Document> {
  return apiClient.put<Document>(
    `/api/projects/${projectId}/documents/${documentId}`,
    data
  );
}

export async function patchDocument(
  projectId: string,
  documentId: string,
  data: PatchDocumentData
): Promise<Document> {
  return apiClient.patch<Document>(
    `/api/projects/${projectId}/documents/${documentId}`,
    data
  );
}

export async function deleteDocument(
  projectId: string,
  documentId: string
): Promise<void> {
  return apiClient.delete(
    `/api/projects/${projectId}/documents/${documentId}`
  );
}

export async function reorderDocument(
  projectId: string,
  documentId: string,
  data: ReorderDocumentData
): Promise<Document> {
  return apiClient.post<Document>(
    `/api/projects/${projectId}/documents/${documentId}/reorder`,
    data
  );
}

export function getExportUrl(projectId: string, documentId: string): string {
  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  return `${API_URL}/api/projects/${projectId}/documents/${documentId}/export`;
}
