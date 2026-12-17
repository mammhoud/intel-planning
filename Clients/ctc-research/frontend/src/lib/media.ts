/**
 * Media source resolution shared by the pages that render CMS image paths.
 *
 * Wagtail page data points at `/media/...` upload paths. A clean deployment can
 * run without that media volume, in which case every such reference 404s and
 * the page shows broken images. The verified static research-art pack ships
 * with the frontend, so pages fall back to it instead of rendering a hole.
 */
const ART_FILES = [
  '/static/images/element/medical.svg',
  '/static/images/element/data-science.svg',
  '/static/images/element/engineering.svg',
  '/static/images/element/30.svg',
] as const;

export const STATIC_RESEARCH_ART: readonly string[] = ART_FILES;

/** Deterministic art pick for a slide/gallery index. */
export function artworkAt(index: number): string {
  const size = ART_FILES.length;
  return ART_FILES[((index % size) + size) % size];
}

/**
 * Resolve a CMS image path.
 *
 * `volumeAvailable` comes from the media manifest: when the backend reports at
 * least one archived item the upload volume is serving files, so the real image
 * is kept. Otherwise a `/media/` reference is known-broken and is replaced.
 */
export function resolveMediaSrc(
  src: string | undefined,
  index: number,
  volumeAvailable: boolean,
): string {
  const value = (src ?? '').trim();
  if (!value) return '';
  if (volumeAvailable || !value.startsWith('/media/')) return value;
  return artworkAt(index);
}
