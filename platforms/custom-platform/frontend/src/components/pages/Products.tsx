/**
 * Products — Inertia TSX page component for the product catalog.
 *
 * Linked to the django-fusion fragment `components.products`.
 */

import { Head } from "@inertiajs/react";
import { FusionFragment } from "@/components/ui/FusionFragment";

export default function Products() {
  return (
    <>
      <Head title="Products" />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-op-ink mb-6">Products</h1>

        <FusionFragment name="components.products" />
      </div>
    </>
  );
}
