/**
 * FusionFragment — bridges Inertia TSX pages with django-fusion `{% comp %}` fragments.
 *
 * A TSX Inertia page component declares which django-fusion fragment it renders
 * via `fragmentName`. The backend renders the same fragment server-side via
 * `{% comp "components.dashboard" /%}`, giving server-rendered HTML for SEO/fallback
 * and client-side interactivity for the SPA road.
 *
 * Contract:
 *   - `name` (dotted) matches the django-fusion `{% comp %}` component name
 *   - `props` match the context keys the fusion component template expects
 *   - Server-rendered HTML from `{% comp %}` is hydrated by this component on the client
 */

import React from "react";

interface FusionFragmentProps {
  /** Dotted fragment name matching a django-fusion {% comp %} component */
  name: string;
  /** Props passed to the fusion component template */
  props?: Record<string, unknown>;
  /** Whether to hydrate client-side (default true) */
  hydrate?: boolean;
}

export default function FusionFragment({
  name,
  props = {},
  hydrate = true,
}: FusionFragmentProps) {
  return (
    <div
      data-fusion-component={name}
      data-fusion-props={JSON.stringify(props)}
      data-fusion-hydrate={String(hydrate)}
    />
  );
}
