'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { usePatchDocument } from './useDocuments';
import debounce from 'lodash/debounce';

interface UseAutosaveOptions {
  projectId: string;
  documentId: string;
  content: string;
  enabled?: boolean;
  debounceMs?: number;
}

interface UseAutosaveReturn {
  isSaving: boolean;
  lastSaved: Date | null;
  error: Error | null;
  saveNow: () => void;
}

export function useAutosave({
  projectId,
  documentId,
  content,
  enabled = true,
  debounceMs = 2000,
}: UseAutosaveOptions): UseAutosaveReturn {
  const [lastSaved, setLastSaved] = useState<Date | null>(null);
  const lastSavedContentRef = useRef(content);
  const mutation = usePatchDocument(projectId);

  // Create debounced save function
  const debouncedSave = useCallback(
    debounce((newContent: string) => {
      if (newContent !== lastSavedContentRef.current) {
        mutation.mutate(
          { documentId, data: { content: newContent } },
          {
            onSuccess: () => {
              lastSavedContentRef.current = newContent;
              setLastSaved(new Date());
            },
          }
        );
      }
    }, debounceMs),
    [documentId, mutation, debounceMs]
  );

  // Trigger autosave on content change
  useEffect(() => {
    if (enabled && content !== lastSavedContentRef.current) {
      debouncedSave(content);
    }

    return () => {
      debouncedSave.cancel();
    };
  }, [content, enabled, debouncedSave]);

  // Save immediately function
  const saveNow = useCallback(() => {
    debouncedSave.cancel();
    if (content !== lastSavedContentRef.current) {
      mutation.mutate(
        { documentId, data: { content } },
        {
          onSuccess: () => {
            lastSavedContentRef.current = content;
            setLastSaved(new Date());
          },
        }
      );
    }
  }, [content, documentId, mutation, debouncedSave]);

  // Update ref when documentId changes
  useEffect(() => {
    lastSavedContentRef.current = content;
  }, [documentId]);

  return {
    isSaving: mutation.isPending,
    lastSaved,
    error: mutation.error,
    saveNow,
  };
}
