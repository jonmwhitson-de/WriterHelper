'use client';

import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { useDocument, useUpdateDocument } from '@/hooks/useDocuments';
import { useProject } from '@/hooks/useProjects';
import { Editor } from '@/components/editor/Editor';
import { Button } from '@/components/ui/button';
import { ArrowLeft, Loader2 } from 'lucide-react';

export default function DocumentPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.projectId as string;
  const documentId = params.documentId as string;

  const { data: project } = useProject(projectId);
  const { data: document, isLoading } = useDocument(projectId, documentId);
  const updateDocument = useUpdateDocument(projectId);

  const handleTitleChange = async (newTitle: string) => {
    if (document && newTitle !== document.title) {
      await updateDocument.mutateAsync({
        documentId,
        data: { title: newTitle },
      });
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  if (!document) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-4">
        <p>Document not found</p>
        <Link href={`/projects/${projectId}`}>
          <Button variant="outline">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Project
          </Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col">
      {/* Header */}
      <div className="flex items-center gap-2 px-4 py-2 border-b bg-card">
        <Link href={`/projects/${projectId}`}>
          <Button variant="ghost" size="sm">
            <ArrowLeft className="h-4 w-4 mr-2" />
            {project?.name || 'Back'}
          </Button>
        </Link>
      </div>

      {/* Editor */}
      <div className="flex-1 min-h-0">
        <Editor
          projectId={projectId}
          documentId={documentId}
          initialContent={document.content}
          initialTitle={document.title}
          onTitleChange={handleTitleChange}
        />
      </div>
    </div>
  );
}
