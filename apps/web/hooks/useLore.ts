'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  createLore,
  deleteLore,
  getLore,
  getLoreTypeStats,
  listLore,
  updateLore,
  type CreateLoreData,
  type UpdateLoreData,
} from '@/lib/api/lore';
import type { LoreType } from '@/types/api';

export function useLore(
  projectId: string,
  params?: {
    lore_type?: LoreType;
    tag?: string;
    search?: string;
  }
) {
  return useQuery({
    queryKey: ['projects', projectId, 'lore', params],
    queryFn: () => listLore(projectId, params),
    enabled: !!projectId,
  });
}

export function useLoreEntry(loreId: string) {
  return useQuery({
    queryKey: ['lore', loreId],
    queryFn: () => getLore(loreId),
    enabled: !!loreId,
  });
}

export function useLoreTypeStats(projectId: string) {
  return useQuery({
    queryKey: ['projects', projectId, 'lore', 'types'],
    queryFn: () => getLoreTypeStats(projectId),
    enabled: !!projectId,
  });
}

export function useCreateLore(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateLoreData) => createLore(projectId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'lore'],
      });
    },
  });
}

export function useUpdateLore(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ loreId, data }: { loreId: string; data: UpdateLoreData }) =>
      updateLore(loreId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'lore'],
      });
      queryClient.invalidateQueries({
        queryKey: ['lore', variables.loreId],
      });
    },
  });
}

export function useDeleteLore(projectId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (loreId: string) => deleteLore(loreId),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'lore'],
      });
    },
  });
}
