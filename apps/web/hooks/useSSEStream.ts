'use client';

import { useState, useCallback, useRef } from 'react';

interface SSEEvent {
  event: string;
  data: Record<string, unknown>;
}

interface UseSSEStreamOptions {
  onToken?: (content: string) => void;
  onComplete?: (data: Record<string, unknown>) => void;
  onError?: (error: Error) => void;
}

interface UseSSEStreamReturn {
  content: string;
  isStreaming: boolean;
  error: Error | null;
  startStream: (url: string, body: Record<string, unknown>) => Promise<void>;
  cancel: () => void;
  reset: () => void;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function useSSEStream(options: UseSSEStreamOptions = {}): UseSSEStreamReturn {
  const [content, setContent] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const reset = useCallback(() => {
    setContent('');
    setError(null);
  }, []);

  const cancel = useCallback(() => {
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
    setIsStreaming(false);
  }, []);

  const startStream = useCallback(
    async (url: string, body: Record<string, unknown>) => {
      // Reset state
      setContent('');
      setError(null);
      setIsStreaming(true);

      // Create abort controller
      abortRef.current = new AbortController();

      try {
        const response = await fetch(`${API_URL}${url}`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(body),
          signal: abortRef.current.signal,
        });

        if (!response.ok) {
          const errorText = await response.text();
          throw new Error(errorText || `Request failed: ${response.status}`);
        }

        const reader = response.body?.getReader();
        const decoder = new TextDecoder();

        if (!reader) {
          throw new Error('No response body');
        }

        let buffer = '';

        while (true) {
          const { done, value } = await reader.read();

          if (done) {
            break;
          }

          // Decode chunk and add to buffer
          buffer += decoder.decode(value, { stream: true });

          // Parse SSE events from buffer
          const lines = buffer.split('\n\n');
          // Keep incomplete event in buffer
          buffer = lines.pop() || '';

          for (const eventBlock of lines) {
            if (!eventBlock.trim()) continue;

            const event = parseSSEEvent(eventBlock);
            if (!event) continue;

            switch (event.event) {
              case 'token':
                const tokenContent = event.data.content as string;
                if (tokenContent) {
                  setContent((prev) => prev + tokenContent);
                  options.onToken?.(tokenContent);
                }
                break;

              case 'done':
                options.onComplete?.(event.data);
                break;

              case 'error':
                const errorMsg = event.data.error as string;
                throw new Error(errorMsg || 'Stream error');

              case 'cancelled':
                // Stream was cancelled, do nothing
                break;
            }
          }
        }
      } catch (err) {
        if (err instanceof Error) {
          if (err.name === 'AbortError') {
            // Intentional cancellation, not an error
            return;
          }
          setError(err);
          options.onError?.(err);
        }
      } finally {
        setIsStreaming(false);
        abortRef.current = null;
      }
    },
    [options]
  );

  return {
    content,
    isStreaming,
    error,
    startStream,
    cancel,
    reset,
  };
}

function parseSSEEvent(eventBlock: string): SSEEvent | null {
  const lines = eventBlock.split('\n');
  let eventType = 'message';
  let data = '';

  for (const line of lines) {
    if (line.startsWith('event: ')) {
      eventType = line.slice(7).trim();
    } else if (line.startsWith('data: ')) {
      data = line.slice(6);
    }
  }

  if (!data) return null;

  try {
    return {
      event: eventType,
      data: JSON.parse(data),
    };
  } catch {
    return null;
  }
}
