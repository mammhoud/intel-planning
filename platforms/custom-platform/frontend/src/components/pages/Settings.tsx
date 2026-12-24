/**
 * Settings — Inertia TSX page component for user settings.
 *
 * Linked to the django-fusion fragment `components.settings`.
 */

import { Head } from "@inertiajs/react";
import { FusionFragment } from "@/components/ui/FusionFragment";

export default function Settings({ user }: { user?: { username?: string; email?: string } }) {
  return (
    <>
      <Head title="Settings" />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-op-ink mb-6">Settings</h1>

        <FusionFragment name="components.settings" props={{ user }} />
      </div>
    </>
  );
}
