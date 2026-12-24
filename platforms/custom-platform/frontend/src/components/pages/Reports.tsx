/**
 * Reports — Inertia TSX page component for reports.
 *
 * Linked to the django-fusion fragment `components.reports`.
 */

import { Head } from "@inertiajs/react";
import { FusionFragment } from "@/components/ui/FusionFragment";

export default function Reports() {
  return (
    <>
      <Head title="Reports" />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-op-ink mb-6">Reports</h1>

        <FusionFragment name="components.reports" />
      </div>
    </>
  );
}
