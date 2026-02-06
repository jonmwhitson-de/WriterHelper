'use client';

import { useState } from 'react';
import { X, Copy, Check, RotateCcw, ArrowDownToLine, Replace } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { AIStreamingText } from './AIStreamingText';
import { useSSEStream } from '@/hooks/useSSEStream';
import { cn } from '@/lib/utils';

type AIAction = 'critique' | 'rewrite' | 'continue' | 'dialogue' | 'continuity';

interface AIPanelProps {
  projectId: string;
  documentId?: string;
  selectedText: string;
  contextBefore?: string;
  contextAfter?: string;
  onClose: () => void;
  onInsert?: (text: string) => void;
  onReplace?: (text: string) => void;
  className?: string;
}

const ACTION_LABELS: Record<AIAction, string> = {
  critique: 'Critique',
  rewrite: 'Rewrite',
  continue: 'Continue',
  dialogue: 'Dialogue Helper',
  continuity: 'Continuity Check',
};

const ACTION_ENDPOINTS: Record<AIAction, string> = {
  critique: '/api/ai/critique',
  rewrite: '/api/ai/rewrite',
  continue: '/api/ai/continue',
  dialogue: '/api/ai/dialogue-helper',
  continuity: '/api/ai/continuity-check',
};

export function AIPanel({
  projectId,
  documentId,
  selectedText,
  contextBefore,
  contextAfter,
  onClose,
  onInsert,
  onReplace,
  className,
}: AIPanelProps) {
  const [activeAction, setActiveAction] = useState<AIAction>('critique');
  const [copied, setCopied] = useState(false);
  const [instructions, setInstructions] = useState('');

  const { content, isStreaming, error, startStream, cancel, reset } = useSSEStream({
    onComplete: () => {
      // Optionally handle completion
    },
  });

  const handleAction = async (action: AIAction) => {
    setActiveAction(action);
    reset();

    const endpoint = ACTION_ENDPOINTS[action];
    const body = {
      project_id: projectId,
      document_id: documentId,
      selected_text: selectedText,
      context_before: contextBefore,
      context_after: contextAfter,
      instructions: instructions || undefined,
    };

    await startStream(endpoint, body);
  };

  const handleCopy = async () => {
    if (content) {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleInsert = () => {
    if (content && onInsert) {
      onInsert(content);
    }
  };

  const handleReplace = () => {
    if (content && onReplace) {
      onReplace(content);
    }
  };

  return (
    <div
      className={cn(
        'w-96 border-l bg-card flex flex-col h-full',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b">
        <h3 className="font-semibold">AI Assist</h3>
        <Button variant="ghost" size="icon" onClick={onClose}>
          <X className="h-4 w-4" />
        </Button>
      </div>

      {/* Action Tabs */}
      <div className="flex flex-wrap gap-1 p-2 border-b bg-muted/50">
        {(Object.keys(ACTION_LABELS) as AIAction[]).map((action) => (
          <Button
            key={action}
            variant={activeAction === action ? 'default' : 'ghost'}
            size="sm"
            onClick={() => handleAction(action)}
            disabled={isStreaming}
            className="text-xs"
          >
            {ACTION_LABELS[action]}
          </Button>
        ))}
      </div>

      {/* Instructions Input */}
      <div className="p-3 border-b">
        <input
          type="text"
          placeholder="Optional instructions..."
          value={instructions}
          onChange={(e) => setInstructions(e.target.value)}
          className="w-full px-3 py-2 text-sm border rounded-md bg-background"
          disabled={isStreaming}
        />
      </div>

      {/* Selected Text Preview */}
      {selectedText && (
        <div className="p-3 border-b bg-muted/30">
          <p className="text-xs text-muted-foreground mb-1">Selected text:</p>
          <p className="text-sm line-clamp-3">{selectedText}</p>
        </div>
      )}

      {/* AI Response */}
      <div className="flex-1 overflow-y-auto p-4">
        <AIStreamingText
          content={content}
          isStreaming={isStreaming}
          error={error}
          placeholder={`Click an action above to get AI feedback on your selected text.`}
        />
      </div>

      {/* Action Buttons */}
      <div className="p-4 border-t bg-muted/30 flex flex-wrap gap-2">
        {isStreaming ? (
          <Button variant="destructive" size="sm" onClick={cancel}>
            Stop
          </Button>
        ) : (
          <>
            <Button
              variant="outline"
              size="sm"
              onClick={() => handleAction(activeAction)}
              disabled={!selectedText}
            >
              <RotateCcw className="h-3 w-3 mr-1" />
              Regenerate
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={handleCopy}
              disabled={!content}
            >
              {copied ? (
                <Check className="h-3 w-3 mr-1" />
              ) : (
                <Copy className="h-3 w-3 mr-1" />
              )}
              {copied ? 'Copied' : 'Copy'}
            </Button>
            {onInsert && (
              <Button
                variant="outline"
                size="sm"
                onClick={handleInsert}
                disabled={!content}
              >
                <ArrowDownToLine className="h-3 w-3 mr-1" />
                Insert
              </Button>
            )}
            {onReplace && (
              <Button
                variant="default"
                size="sm"
                onClick={handleReplace}
                disabled={!content}
              >
                <Replace className="h-3 w-3 mr-1" />
                Replace
              </Button>
            )}
          </>
        )}
      </div>
    </div>
  );
}
