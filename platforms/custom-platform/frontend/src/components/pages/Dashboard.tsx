/**
 * Dashboard — Inertia TSX page component for the authenticated dashboard.
 *
 * Linked to the django-fusion fragment `components.dashboard` via FusionFragment.
 * Server-rendered HTML from {% comp %} provides SEO/fallback; this TSX component
 * hydrates client-side for interactivity.
 */

import { Head } from "@inertiajs/react";
import { FusionFragment } from "@/components/ui/FusionFragment";

export default function Dashboard({
  welcomeMessage,
  stats,
}: {
  welcomeMessage?: string;
  stats?: Array<{ label: string; value: string | number }>;
}) {
  return (
    <>
      <Head title="Dashboard" />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-op-ink mb-6">
          {welcomeMessage ?? "Dashboard"}
        </h1>

        {stats && stats.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            {stats.map((stat) => (
              <div
                key={stat.label}
                className="bg-op-card p-6 rounded-xl border border-op-line shadow-sm"
              >
                <p className="text-sm text-op-muted mb-2">{stat.label}</p>
                <p className="text-2xl font-semibold text-op-ink">
                  {stat.value}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <FusionFragment name="components.dashboard" />
        )}
      </div>
    </>
  );
}
