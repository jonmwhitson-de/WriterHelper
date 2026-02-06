'use client';

import { cn } from '@/lib/utils';
import { Loader2 } from 'lucide-react';

interface AIStreamingTextProps {
  content: string;
  isStreaming: boolean;
  error: Error | null;
  className?: string;
  placeholder?: string;
}

export function AIStreamingText({
  content,
  isStreaming,
  error,
  className,
  placeholder = 'AI response will appear here...',
}: AIStreamingTextProps) {
  if (error) {
    return (
      <div className={cn('p-4 rounded-lg bg-destructive/10 text-destructive', className)}>
        <p className="font-medium">Error</p>
        <p className="text-sm mt-1">{error.message}</p>
      </div>
    );
  }

  if (!content && !isStreaming) {
    return (
      <div className={cn('p-4 text-muted-foreground italic', className)}>
        {placeholder}
      </div>
    );
  }

  return (
    <div className={cn('relative', className)}>
      <div className="prose prose-sm max-w-none whitespace-pre-wrap">
        {content}
        {isStreaming && (
          <span className="inline-block w-2 h-4 ml-0.5 bg-primary animate-pulse" />
        )}
      </div>
      {isStreaming && (
        <div className="absolute top-0 right-0 flex items-center gap-2 text-xs text-muted-foreground">
          <Loader2 className="h-3 w-3 animate-spin" />
          Generating...
        </div>
      )}
    </div>
  );
}
