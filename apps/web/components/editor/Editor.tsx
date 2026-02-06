'use client';

import { useEditor, EditorContent } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
import Placeholder from '@tiptap/extension-placeholder';
import CharacterCount from '@tiptap/extension-character-count';
import { useCallback, useEffect, useState } from 'react';
import { EditorToolbar } from './EditorToolbar';
import { AIPanel } from '../ai/AIPanel';
import { useAutosave } from '@/hooks/useAutosave';

interface EditorProps {
  projectId: string;
  documentId: string;
  initialContent: string;
  initialTitle: string;
  onTitleChange?: (title: string) => void;
}

export function Editor({
  projectId,
  documentId,
  initialContent,
  initialTitle,
  onTitleChange,
}: EditorProps) {
  const [title, setTitle] = useState(initialTitle);
  const [aiPanelOpen, setAiPanelOpen] = useState(false);
  const [selectedText, setSelectedText] = useState('');
  const [contextBefore, setContextBefore] = useState('');
  const [contextAfter, setContextAfter] = useState('');

  const editor = useEditor({
    extensions: [
      StarterKit.configure({
        heading: { levels: [1, 2, 3] },
      }),
      Placeholder.configure({
        placeholder: 'Start writing your story...',
      }),
      CharacterCount,
    ],
    content: initialContent ? parseContent(initialContent) : '',
    onUpdate: ({ editor }) => {
      // Content updates handled by autosave
    },
    onSelectionUpdate: ({ editor }) => {
      const { from, to } = editor.state.selection;
      if (from !== to) {
        const text = editor.state.doc.textBetween(from, to, ' ');
        setSelectedText(text);

        // Get context around selection
        const docSize = editor.state.doc.content.size;
        const beforeStart = Math.max(0, from - 500);
        const afterEnd = Math.min(docSize, to + 200);

        setContextBefore(editor.state.doc.textBetween(beforeStart, from, ' '));
        setContextAfter(editor.state.doc.textBetween(to, afterEnd, ' '));
      } else {
        setSelectedText('');
      }
    },
    editorProps: {
      attributes: {
        class: 'prose prose-lg max-w-none focus:outline-none min-h-[500px]',
      },
    },
  });

  // Get content as JSON string for autosave
  const content = editor ? JSON.stringify(editor.getJSON()) : '';

  const { isSaving, lastSaved } = useAutosave({
    projectId,
    documentId,
    content,
    enabled: true,
  });

  // Handle title change
  const handleTitleChange = useCallback(
    (newTitle: string) => {
      setTitle(newTitle);
      onTitleChange?.(newTitle);
    },
    [onTitleChange]
  );

  // Insert text at cursor
  const insertAtCursor = useCallback(
    (text: string) => {
      if (editor) {
        editor.chain().focus().insertContent(text).run();
      }
    },
    [editor]
  );

  // Replace selection with text
  const replaceSelection = useCallback(
    (text: string) => {
      if (editor) {
        editor.chain().focus().deleteSelection().insertContent(text).run();
      }
    },
    [editor]
  );

  // Get word count
  const wordCount = editor?.storage.characterCount?.words() || 0;

  // Update editor content when document changes
  useEffect(() => {
    if (editor && initialContent) {
      const parsed = parseContent(initialContent);
      if (JSON.stringify(editor.getJSON()) !== JSON.stringify(parsed)) {
        editor.commands.setContent(parsed);
      }
    }
  }, [editor, initialContent, documentId]);

  // Update title when document changes
  useEffect(() => {
    setTitle(initialTitle);
  }, [initialTitle, documentId]);

  return (
    <div className="flex h-full">
      <div className="flex-1 flex flex-col min-w-0">
        {/* Toolbar */}
        <EditorToolbar
          editor={editor}
          title={title}
          onTitleChange={handleTitleChange}
          wordCount={wordCount}
          isSaving={isSaving}
          lastSaved={lastSaved}
          onAiPanelToggle={() => setAiPanelOpen(!aiPanelOpen)}
          aiPanelOpen={aiPanelOpen}
          hasSelection={!!selectedText}
        />

        {/* Editor */}
        <div className="flex-1 overflow-y-auto p-8">
          <EditorContent editor={editor} />
        </div>
      </div>

      {/* AI Panel */}
      {aiPanelOpen && (
        <AIPanel
          projectId={projectId}
          documentId={documentId}
          selectedText={selectedText}
          contextBefore={contextBefore}
          contextAfter={contextAfter}
          onClose={() => setAiPanelOpen(false)}
          onInsert={insertAtCursor}
          onReplace={replaceSelection}
        />
      )}
    </div>
  );
}

function parseContent(content: string): any {
  if (!content) return '';

  try {
    return JSON.parse(content);
  } catch {
    // If not valid JSON, treat as plain text
    return {
      type: 'doc',
      content: [
        {
          type: 'paragraph',
          content: [{ type: 'text', text: content }],
        },
      ],
    };
  }
}
