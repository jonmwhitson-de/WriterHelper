'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  createDocument,
  deleteDocument,
  getDocument,
  listDocuments,
  patchDocument,
  reorderDocument,
  updateDocument,
  type CreateDocumentData,
  type PatchDocumentData,
  type ReorderDocumentData,
  type UpdateDocumentData,
} from '@/lib/api/documents';

export function useDocuments(projectId: string) {
  return useQuery({
    queryKey: ['projects', projectId, 'documents'],
    queryFn: () => listDocuments(projectId),
    enabled: !!projectId,
  });
}

export function useDocument(projectId: string, documentId: string) {
  return useQuery({
    queryKey: ['projects', projectId, 'documents', documentId],
    queryFn: () => getDocument(projectId, documentId),
    enabled: !!projectId && !!documentId,
  });
}

export function useCreateDocument(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateDocumentData) => createDocument(projectId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'documents'],
      });
    },
  });
}

export function useUpdateDocument(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      documentId,
      data,
    }: {
      documentId: string;
      data: UpdateDocumentData;
    }) => updateDocument(projectId, documentId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'documents'],
      });
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'documents', variables.documentId],
      });
    },
  });
}

export function usePatchDocument(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      documentId,
      data,
    }: {
      documentId: string;
      data: PatchDocumentData;
    }) => patchDocument(projectId, documentId, data),
    onSuccess: (_, variables) => {
      // Don't invalidate tree on autosave to avoid flicker
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'documents', variables.documentId],
      });
    },
  });
}

export function useDeleteDocument(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (documentId: string) => deleteDocument(projectId, documentId),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'documents'],
      });
    },
  });
}

export function useReorderDocument(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      documentId,
      data,
    }: {
      documentId: string;
      data: ReorderDocumentData;
    }) => reorderDocument(projectId, documentId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'documents'],
      });
    },
  });
}
