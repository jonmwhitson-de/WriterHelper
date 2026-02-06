'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useLore, useLoreTypeStats, useDeleteLore } from '@/hooks/useLore';
import { useProject } from '@/hooks/useProjects';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import {
  ArrowLeft,
  Plus,
  Search,
  Trash2,
  Loader2,
  User,
  MapPin,
  Users,
  Sparkles,
  Book,
  Package,
  Clock,
  GitBranch,
  Palette,
  Dna,
} from 'lucide-react';
import { LORE_TYPE_LABELS } from '@/lib/api/lore';
import type { LoreType } from '@/types/api';

const LORE_TYPE_ICON_MAP: Record<LoreType, React.ReactNode> = {
  character: <User className="h-4 w-4" />,
  location: <MapPin className="h-4 w-4" />,
  faction: <Users className="h-4 w-4" />,
  species: <Dna className="h-4 w-4" />,
  item: <Package className="h-4 w-4" />,
  magic_rule: <Sparkles className="h-4 w-4" />,
  timeline_event: <Clock className="h-4 w-4" />,
  glossary: <Book className="h-4 w-4" />,
  plot_rule: <GitBranch className="h-4 w-4" />,
  theme: <Palette className="h-4 w-4" />,
};

export default function LoreLibraryPage() {
  const params = useParams();
  const projectId = params.projectId as string;

  const [search, setSearch] = useState('');
  const [selectedType, setSelectedType] = useState<LoreType | null>(null);

  const { data: project } = useProject(projectId);
  const { data: stats } = useLoreTypeStats(projectId);
  const { data: loreEntries, isLoading } = useLore(projectId, {
    lore_type: selectedType || undefined,
    search: search || undefined,
  });
  const deleteLore = useDeleteLore(projectId);

  const handleDelete = async (e: React.MouseEvent, id: string, name: string) => {
    e.preventDefault();
    if (confirm(`Delete "${name}"?`)) {
      await deleteLore.mutateAsync(id);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-4">
            <Link href={`/projects/${projectId}`}>
              <Button variant="ghost" size="icon">
                <ArrowLeft className="h-4 w-4" />
              </Button>
            </Link>
            <div>
              <h1 className="text-3xl font-bold">Lore Library</h1>
              <p className="text-muted-foreground">{project?.name}</p>
            </div>
          </div>
          <Link href={`/projects/${projectId}/lore/builder`}>
            <Button className="gap-2">
              <Plus className="h-4 w-4" />
              Create with AI
            </Button>
          </Link>
        </div>

        <div className="grid grid-cols-4 gap-6">
          {/* Sidebar - Type Filter */}
          <div className="space-y-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm">Filter by Type</CardTitle>
              </CardHeader>
              <CardContent className="space-y-1">
                <button
                  onClick={() => setSelectedType(null)}
                  className={`w-full text-left px-3 py-2 rounded text-sm ${
                    !selectedType ? 'bg-primary text-primary-foreground' : 'hover:bg-muted'
                  }`}
                >
                  All Types
                </button>
                {(Object.keys(LORE_TYPE_LABELS) as LoreType[]).map((type) => (
                  <button
                    key={type}
                    onClick={() => setSelectedType(type)}
                    className={`w-full text-left px-3 py-2 rounded text-sm flex items-center gap-2 ${
                      selectedType === type
                        ? 'bg-primary text-primary-foreground'
                        : 'hover:bg-muted'
                    }`}
                  >
                    {LORE_TYPE_ICON_MAP[type]}
                    <span className="flex-1">{LORE_TYPE_LABELS[type]}</span>
                    {stats?.[type] && (
                      <span className="text-xs opacity-60">{stats[type]}</span>
                    )}
                  </button>
                ))}
              </CardContent>
            </Card>
          </div>

          {/* Main Content */}
          <div className="col-span-3 space-y-4">
            {/* Search */}
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search lore..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-10"
              />
            </div>

            {/* Lore Grid */}
            {isLoading ? (
              <div className="flex items-center justify-center py-12">
                <Loader2 className="h-8 w-8 animate-spin" />
              </div>
            ) : !loreEntries || loreEntries.length === 0 ? (
              <div className="text-center py-12">
                <Book className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                <h2 className="text-xl font-semibold mb-2">No lore entries</h2>
                <p className="text-muted-foreground mb-4">
                  Start building your world bible.
                </p>
                <Link href={`/projects/${projectId}/lore/builder`}>
                  <Button>
                    <Plus className="h-4 w-4 mr-2" />
                    Create with AI
                  </Button>
                </Link>
              </div>
            ) : (
              <div className="grid gap-4 md:grid-cols-2">
                {loreEntries.map((entry) => (
                  <Card key={entry.id} className="group hover:shadow-md transition-shadow">
                    <Link href={`/projects/${projectId}/lore/${entry.id}`}>
                      <CardHeader className="pb-2">
                        <div className="flex items-start justify-between">
                          <div className="flex items-center gap-2">
                            <span className="text-muted-foreground">
                              {LORE_TYPE_ICON_MAP[entry.lore_type]}
                            </span>
                            <CardTitle className="text-lg">{entry.name}</CardTitle>
                          </div>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-8 w-8 opacity-0 group-hover:opacity-100"
                            onClick={(e) => handleDelete(e, entry.id, entry.name)}
                          >
                            <Trash2 className="h-4 w-4 text-destructive" />
                          </Button>
                        </div>
                        <span className="text-xs text-muted-foreground bg-muted px-2 py-0.5 rounded w-fit">
                          {LORE_TYPE_LABELS[entry.lore_type]}
                        </span>
                      </CardHeader>
                      <CardContent>
                        {entry.description && (
                          <p className="text-sm text-muted-foreground line-clamp-2 mb-2">
                            {entry.description}
                          </p>
                        )}
                        {entry.fact_count > 0 && (
                          <p className="text-xs text-muted-foreground">
                            {entry.fact_count} extracted facts
                          </p>
                        )}
                      </CardContent>
                    </Link>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
