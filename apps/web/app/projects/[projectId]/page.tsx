'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useParams, useRouter } from 'next/navigation';
import { useProject, useProjectStats } from '@/hooks/useProjects';
import { useDocuments, useCreateDocument, useDeleteDocument } from '@/hooks/useDocuments';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import {
  ArrowLeft,
  Plus,
  FileText,
  FolderOpen,
  Trash2,
  BookOpen,
  Loader2,
  BarChart3,
} from 'lucide-react';
import type { DocumentTreeNode } from '@/lib/api/documents';
import { formatWordCount } from '@/lib/utils';

export default function ProjectPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.projectId as string;

  const { data: project, isLoading: projectLoading } = useProject(projectId);
  const { data: stats } = useProjectStats(projectId);
  const { data: documents, isLoading: docsLoading } = useDocuments(projectId);
  const createDocument = useCreateDocument(projectId);
  const deleteDocument = useDeleteDocument(projectId);

  const [showCreate, setShowCreate] = useState(false);
  const [newDocTitle, setNewDocTitle] = useState('');

  const handleCreate = async () => {
    if (!newDocTitle.trim()) return;

    const doc = await createDocument.mutateAsync({
      title: newDocTitle,
    });

    setNewDocTitle('');
    setShowCreate(false);
    router.push(`/projects/${projectId}/documents/${doc.id}`);
  };

  const handleDelete = async (e: React.MouseEvent, docId: string, title: string) => {
    e.preventDefault();
    e.stopPropagation();
    if (confirm(`Delete "${title}"?`)) {
      await deleteDocument.mutateAsync(docId);
    }
  };

  if (projectLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  if (!project) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p>Project not found</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-center gap-4 mb-8">
          <Link href="/projects">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-4 w-4" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold">{project.name}</h1>
            {project.genre && (
              <span className="text-sm text-muted-foreground">{project.genre}</span>
            )}
          </div>
        </div>

        {/* Stats */}
        {stats && (
          <div className="grid grid-cols-3 gap-4 mb-8">
            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center gap-2">
                  <FileText className="h-4 w-4 text-muted-foreground" />
                  <span className="text-2xl font-bold">{stats.document_count}</span>
                </div>
                <p className="text-sm text-muted-foreground">Documents</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center gap-2">
                  <BookOpen className="h-4 w-4 text-muted-foreground" />
                  <span className="text-2xl font-bold">{stats.lore_count}</span>
                </div>
                <p className="text-sm text-muted-foreground">Lore Entries</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center gap-2">
                  <BarChart3 className="h-4 w-4 text-muted-foreground" />
                  <span className="text-2xl font-bold">
                    {formatWordCount(stats.total_word_count)}
                  </span>
                </div>
                <p className="text-sm text-muted-foreground">Total Words</p>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Quick Actions */}
        <div className="flex gap-4 mb-8">
          <Button onClick={() => setShowCreate(true)}>
            <Plus className="h-4 w-4 mr-2" />
            New Document
          </Button>
          <Link href={`/projects/${projectId}/lore`}>
            <Button variant="outline">
              <BookOpen className="h-4 w-4 mr-2" />
              Lore Library
            </Button>
          </Link>
        </div>

        {/* Create Document Form */}
        {showCreate && (
          <Card className="mb-8">
            <CardHeader>
              <CardTitle>Create Document</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <Input
                placeholder="Document Title"
                value={newDocTitle}
                onChange={(e) => setNewDocTitle(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
              />
              <div className="flex gap-2">
                <Button onClick={handleCreate} disabled={!newDocTitle.trim()}>
                  Create
                </Button>
                <Button variant="outline" onClick={() => setShowCreate(false)}>
                  Cancel
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Documents List */}
        <Card>
          <CardHeader>
            <CardTitle>Documents</CardTitle>
          </CardHeader>
          <CardContent>
            {docsLoading ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="h-6 w-6 animate-spin" />
              </div>
            ) : !documents || documents.length === 0 ? (
              <div className="text-center py-8 text-muted-foreground">
                <FileText className="h-8 w-8 mx-auto mb-2 opacity-50" />
                <p>No documents yet</p>
              </div>
            ) : (
              <div className="space-y-1">
                {documents.map((doc) => (
                  <DocumentItem
                    key={doc.id}
                    doc={doc}
                    projectId={projectId}
                    onDelete={handleDelete}
                    level={0}
                  />
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function DocumentItem({
  doc,
  projectId,
  onDelete,
  level,
}: {
  doc: DocumentTreeNode;
  projectId: string;
  onDelete: (e: React.MouseEvent, id: string, title: string) => void;
  level: number;
}) {
  return (
    <>
      <Link
        href={doc.is_folder ? '#' : `/projects/${projectId}/documents/${doc.id}`}
        className="flex items-center gap-2 p-2 rounded hover:bg-muted group"
        style={{ paddingLeft: `${level * 16 + 8}px` }}
      >
        {doc.is_folder ? (
          <FolderOpen className="h-4 w-4 text-muted-foreground" />
        ) : (
          <FileText className="h-4 w-4 text-muted-foreground" />
        )}
        <span className="flex-1">{doc.title}</span>
        {!doc.is_folder && (
          <span className="text-xs text-muted-foreground">
            {doc.word_count.toLocaleString()} words
          </span>
        )}
        <Button
          variant="ghost"
          size="icon"
          className="h-6 w-6 opacity-0 group-hover:opacity-100"
          onClick={(e) => onDelete(e, doc.id, doc.title)}
        >
          <Trash2 className="h-3 w-3 text-destructive" />
        </Button>
      </Link>
      {doc.children?.map((child) => (
        <DocumentItem
          key={child.id}
          doc={child}
          projectId={projectId}
          onDelete={onDelete}
          level={level + 1}
        />
      ))}
    </>
  );
}
