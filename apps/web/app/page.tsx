import Link from 'next/link';
import { BookOpen, Feather, Sparkles, Database } from 'lucide-react';

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-background to-muted">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold mb-4">Fiction Studio</h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            A local-first fiction writing assistant with AI-powered tools for
            critique, rewriting, and world-building.
          </p>
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16">
          <FeatureCard
            icon={<Feather className="h-8 w-8" />}
            title="AI Writing Assist"
            description="Get intelligent suggestions for rewrites, continuations, and dialogue improvements."
          />
          <FeatureCard
            icon={<BookOpen className="h-8 w-8" />}
            title="Lore Builder"
            description="Create and manage your world bible with AI-assisted character, location, and magic system development."
          />
          <FeatureCard
            icon={<Sparkles className="h-8 w-8" />}
            title="Continuity Check"
            description="Automatically detect contradictions and inconsistencies with your established lore."
          />
          <FeatureCard
            icon={<Database className="h-8 w-8" />}
            title="Local-First"
            description="All processing happens on your machine. Your creative work stays private."
          />
        </div>

        {/* CTA */}
        <div className="text-center">
          <Link
            href="/projects"
            className="inline-flex items-center gap-2 bg-primary text-primary-foreground px-8 py-4 rounded-lg text-lg font-medium hover:bg-primary/90 transition-colors"
          >
            <BookOpen className="h-5 w-5" />
            Open Projects
          </Link>
        </div>

        {/* Status */}
        <div className="mt-16 text-center text-sm text-muted-foreground">
          <p>Running in local-only mode</p>
        </div>
      </div>
    </main>
  );
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <div className="bg-card border rounded-lg p-6">
      <div className="text-primary mb-4">{icon}</div>
      <h3 className="text-lg font-semibold mb-2">{title}</h3>
      <p className="text-muted-foreground text-sm">{description}</p>
    </div>
  );
}
