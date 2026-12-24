import type { LangCode } from './translations';

export const SUPPORTED_LANGUAGE_CODES: LangCode[] = ['en', 'ar', 'sv', 'fr', 'de', 'es', 'pt'];

/**
 * Custom Platforms Landing API client — fetches all data from the Wagtail/django-fusion backend.
 *
 * Every piece of content (branding, navigation, page data, contact info,
 * footer links) comes from the backend via these endpoints. No content is
 * hardcoded in the frontend — site.ts holds only config (URLs, keys).
 *
 * Backend endpoints (see apps/pages/api.py):
 *   GET /apis/site/settings/   — branding, social links, footer
 *   GET /apis/navigation/      — nav links from published pages
 *   GET /apis/contact/         — contact methods + form
 *   GET /apis/pages/<slug>/    — full page data (JSON)
 *   GET /apis/pages/           — page list
 */

/** Build-time content locale for static Astro output (override with PUBLIC_CONTENT_LANGUAGE=ar). */
export const CONTENT_LANGUAGE: LangCode = (() => {
  const requested = import.meta.env.PUBLIC_CONTENT_LANGUAGE as string | undefined;
  return requested && SUPPORTED_LANGUAGE_CODES.includes(requested as LangCode)
    ? (requested as LangCode)
    : 'en';
})();

const LANGUAGE_STORAGE_KEY = 'fusion-lang';

/** Read the server-aligned browser preference without making content a fallback. */
export function getStoredContentLanguage(fallback: LangCode = CONTENT_LANGUAGE): LangCode {
  if (typeof window === 'undefined') return fallback;
  try {
    const stored = window.sessionStorage.getItem(LANGUAGE_STORAGE_KEY)
      || window.localStorage.getItem(LANGUAGE_STORAGE_KEY)
      || document.cookie.match(/(?:^|; )django_language=([^;]+)/)?.[1];
    return SUPPORTED_LANGUAGE_CODES.includes(stored as LangCode) ? stored as LangCode : fallback;
  } catch {
    return fallback;
  }
}

/** Base URL for the Django backend. Set PUBLIC_FUSION_API_URL env var to override. */
export const API_BASE: string =
  (import.meta.env.PUBLIC_FUSION_API_URL as string | undefined) ||
  // Use an explicit IPv4 loopback by default. On Linux, `localhost` can
  // resolve to ::1 first while Django's development server is bound to
  // 127.0.0.1, which makes Astro's static build fail with ECONNREFUSED.
  'http://127.0.0.1:8074';

async function fetchJSON<T>(path: string, language: LangCode = getStoredContentLanguage()): Promise<T> {
  const hasLanguage = /[?&](?:lang|language)=/.test(path);
  const separator = path.includes('?') ? '&' : '?';
  const url = `${API_BASE}${path}${hasLanguage ? '' : `${separator}lang=${encodeURIComponent(language)}`}`;
  const res = await fetch(url, {
    credentials: 'include',
    headers: { Accept: 'application/json', 'Accept-Language': language },
  });
  if (!res.ok) {
    throw new Error(`API ${path} returned ${res.status}`);
  }
  return res.json() as Promise<T>;
}

// ── Types ──────────────────────────────────────────────────────────────────

export interface SocialLink {
  platform: string;
  label: string;
  url: string;
  icon_class: string;
}

export interface FooterLink {
  label: string;
  url: string;
}

export interface FooterLinkGroup {
  title: string;
  links: FooterLink[];
}

export interface SiteSettings {
  site_name: string;
  site_tagline: string;
  logo_url: string | null;
  favicon_url: string | null;
  meta_description: string;
  meta_keywords: string;
  meta_author: string;
  og_image_url: string | null;
  twitter_handle: string;
  analytics_provider: string;
  google_tag_manager_id: string;
  google_analytics_id: string;
  nav_show_home: boolean;
  nav_show_contact: boolean;
  nav_cta_label: string;
  nav_cta_url: string;
  footer_description: string;
  footer_address: string;
  footer_phone: string;
  footer_email: string;
  footer_copyright: string;
  footer_text_secondary: string;
  footer_banner_enabled: boolean;
  footer_banner_text: string;
  footer_banner_style: '' | 'info' | 'offer' | 'alert' | 'success';
  newsletter_prompt: string;
  google_play_url: string;
  apple_store_url: string;
  privacy_policy_url: string;
  terms_of_use_url: string;
  /** Storefront currency (SiteSettings.currency, else the server default). */
  currency: string;
  social_links: SocialLink[];
  footer_link_groups: FooterLinkGroup[];
}

export interface NavItem {
  label: string;
  href: string;
  active?: boolean;
  /** Dropdown subpages (live Wagtail children) — empty for leaf nav items. */
  children?: { label: string; href: string; active?: boolean }[];
}

export interface NavigationData {
  nav_items: NavItem[];
  language?: LangCode;
  available_languages?: LangCode[];
}

/**
 * Fragment contract (GET /apis/fragments/) — declared once in the backend
 * (`apps/handlers/fragments.py`). `routes` maps a public path to the fragment
 * endpoint that swaps into the shell's #page-region; `options` carries the
 * swap strategy. The Header renders its HTMX navigation attributes from this
 * payload, so a new page is one backend declaration, never a frontend edit.
 */
export interface FragmentRoute {
  name: string;
  endpoint: string;
  push_url: string;
  args: string[];
}

export interface FragmentContract {
  version: number;
  source?: string;
  target: string;
  endpoint: string;
  options: {
    target?: string;
    swap?: string;
    push_url?: boolean;
    history?: boolean;
    scroll?: string;
    sse?: boolean;
    timeout_ms?: number;
  };
  base_context: string[];
  routes: Record<string, FragmentRoute>;
  fragments: {
    name: string;
    model: string;
    slug: string;
    route: string;
    endpoint: string;
    endpoint_for: string;
    args: string[];
    template: string;
    fragment: string;
    context: string[];
  }[];
}

export interface ContentLanguage {
  code: string;
  name: string;
  native: string;
  dir: 'ltr' | 'rtl';
  flag?: string;
}

export interface ContentLanguagesData {
  languages: ContentLanguage[];
  coverage: Record<string, number>;
  ui_languages?: string[];
}

export interface ContactMethod {
  type: string;
  label: string;
  value: string;
  href: string;
}

export interface ContactData {
  title: string;
  description: string;
  methods: ContactMethod[];
  form_title: string;
  form_description: string;
  topics: string[];
}

export interface BlogSnippet {
  title?: string;
  language?: string;
  code?: string;
  render_preview?: boolean;
  related_post_href?: string;
  related_post_title?: string;
}

export interface PageData {
  id?: number;
  slug: string;
  title: string;
  type: string;
  show_in_nav: boolean;
  seo_title: string;
  search_description: string;
  hero?: {
    badge?: string;
    title?: string;
    accent?: string;
    subtitle?: string;
    primary_cta?: { label: string; href: string; style?: string } | null;
    secondary_cta?: { label: string; href: string; style?: string } | null;
    trusted_by?: string;
  };
  cta?: {
    title?: string;
    subtitle?: string;
    primary_cta?: { label: string; href: string; style?: string } | null;
    secondary_cta?: { label: string; href: string; style?: string } | null;
  };
  body?: string;
  /** One-card webinar-library teaser shown after the hero (home). */
  learning_teaser?: { kicker?: string; title?: string; href?: string; cta?: string } | null;
  stats?: Record<string, any>[];
  features?: Record<string, any>[];
  testimonials?: Record<string, any>[];
  pricing?: Record<string, any>[];
  faq?: Record<string, any>[];
  projects?: Record<string, any>[];
  services?: Record<string, any>[];
  process?: Record<string, any>[];
  phases?: { id: number; slug: string; title: string; phase_number?: number; phase_label?: string; href: string }[];
  blog?: Record<string, any>[];
  tech?: string[];
  editions?: Record<string, any>[];
  comparison?: Record<string, any>[];
  applications?: Record<string, any>[];
  /** Product business profile (ProductPage.profile) — ICP, capacity, reports, channels, tone. */
  profile?: Record<string, any>[];
  /** Flattened BlogPostPage snippet items from the page API. */
  snippets?: BlogSnippet[];
  /** ShopPage storefront — the Product snippet cards (same flattening /apis/shop/ returns). */
  shop_items?: ShopItem[];
  /** Editorial media-gallery blocks (ProductPage.gallery — screenshots, GIFs, videos). */
  gallery?: Record<string, any>[];
  /** Deduplicated edition captures used by the product detail gallery. */
  preview_gallery?: PreviewMedia[];
  products?: {
    title: string;
    slug: string;
    tagline: string;
    version?: string;
    href: string;
    category?: string;
    logo_style?: string;
    status?: string;
    display_mode?: string;
    excerpt?: string;
    /** Catalog language + unified currency — snippet contract (en / ar / …). */
    language?: string;
    currency?: string;
    price?: string;
    editions?: { name: string; price: string; period?: string; tier?: string; featured?: boolean; offer_label?: string; offer_old_price?: string }[];
    tech?: string[];
  }[];
  // ProductPage catalog fields
  logo_style?: string;
  version?: string;
  tagline?: string;
  status?: string;
  // DisplayModeMixin — how the page is surfaced: page / modal / both.
  display_mode?: string;
  // BrandPage — editor-authored hex palettes keyed by product slug.
  palette_overrides?: Record<string, string[]>;
  hidden?: boolean;
  // Wagtail-managed Services subpages
  phase_number?: number;
  phase_label?: string;
  outcomes?: Array<string | Record<string, any>>;
  prompts?: { slug: string; title: string; href: string }[];
  prompt?: string;
  context?: string;
  output?: string;
  tool?: string;
  phase?: { title: string; slug: string; href: string };
  contact?: Record<string, any>[];
  /** Block-level section headings (eyebrow/title/description) in document
      order — the flattened item lists drop these, so section titles come
      from here instead of hardcoded frontend copy. */
  sections?: { field: string; block: string; eyebrow?: string; title?: string; description?: string }[];
  // Blog post meta (BlogPostPage detail pages)
  category?: string;
  post_date?: string;
  read_time?: string;
  excerpt?: string;
  language?: LangCode;
  available_languages?: LangCode[];
  // BlogPostPage enhancements — hero screenshot + screenshot variants.
  hero_screenshot_url?: string;
  variants?: {
    type?: string;
    name?: string;
    screenshot_url?: string;
    caption?: string;
    link_label?: string;
    link_href?: string;
  }[];
  translation_source?: 'model' | 'fallback' | 'canonical';
  translation_language?: LangCode;
}

export interface PageListItem {
  id: number;
  slug: string;
  title: string;
  type: string;
}

export interface PageListData {
  pages: PageListItem[];
  total: number;
}

export interface PreviewMedia {
  url: string;
  kind?: 'image' | 'gif' | 'video';
  poster?: string;
  label?: string;
  alt?: string;
}

export interface PricingProduct {
  slug: string;
  title: string;
  tagline: string;
  version?: string;
  logo_style: string;
  status: string;
  display_mode?: string;
  href: string;
  editions: {
    name: string;
    price: string;
    period: string;
    tagline: string;
    tier: string;
    featured: boolean;
    features?: string[];
    offer_label?: string;
    offer_old_price?: string;
    cta_label?: string;
    cta_href?: string;
    preview_href?: string;
    preview_images?: PreviewMedia[];
  }[];
}

export interface PricingData {
  products: PricingProduct[];
}

export interface CourseCard {
  id: number;
  title: string;
  slug: string;
  short_description: string;
  image_url: string | null;
  instructor: string;
  price: number;
  original_price: number | null;
  difficulty: string;
  language: string;
  duration: number;
  rating: number;
  reviews_count: number;
  is_featured: boolean;
  has_certificate: boolean;
}

export interface CourseListData {
  data: CourseCard[];
  pagination: {
    page: number;
    per_page: number;
    total: number;
    total_pages: number;
  };
}

export interface CourseDetail extends Omit<CourseCard, 'instructor'> {
  description: string;
  overview: unknown;
  preview_video_url: string[];
  objectives: string[];
  requirements: string[];
  target_audience: string[];
  specializations: string[];
  tags: string[];
  discount_percentage: number;
  enrollment_count: number;
  // Pricing & offer extras (Course model fields/properties, see
  // apps/learning/models/courses/info.py) — the detail page renders
  // free/discounted pricing from these.
  is_free: boolean;
  is_discounted: boolean;
  current_price: number;
  discount_percentage_calculated: number;
  discount_until: string | null;
  enrolled_count: number;
  average_rating: number;
  header_image: string | null;
  instructor: {
    name: string;
    username: string;
    bio: string;
    profile: {
      avatar: string | null;
      title: string;
      bio: string;
      website: string | null;
      linkedin: string | null;
    } | null;
  };
  modules: {
    id: string | number;
    title: string;
    description: string;
    lessons: { id: string | number; title: string; is_preview: boolean; duration: number }[];
  }[];
}

/** One row of the editor-managed Product snippet catalog (/apis/products/). */
export interface CatalogProduct {
  id: number;
  title: string;
  slug: string;
  detail_slug: string;
  short_description: string;
  description: string;
  category: string;
  language: string;
  price: string;
  currency: string;
  is_free: boolean;
  is_featured: boolean;
  version: string;
  status: string;
  href: string;
}

// ── Shop (ecomm plugin storefront contract) ──────────────────────────────

/** One storefront card from /apis/shop/ (the Product snippet catalog, shop-shaped). */
export interface ShopItem {
  id: number;
  title: string;
  slug: string;
  href: string;
  short_description: string;
  category: string;
  language: string;
  currency: string;
  price: string;
  version: string;
  status: string;
  is_free: boolean;
  is_featured: boolean;
}

/** One cart line — the server-side Cart row flattened for the island. */
export interface CartLine {
  product_id: number;
  /** Set when the line is a learning course instead of a catalog product. */
  course_id?: number | null;
  title: string;
  slug: string;
  quantity: number;
  unit_price: string;
  line_total: string;
}

/** Cart summary served by /apis/shop/ and every /apis/ecomm/* mutation. */
export interface CartState {
  count: number;
  total: string;
  currency: string;
  lines: CartLine[];
}

export interface ShopData {
  items: ShopItem[];
  cart: CartState;
}

export interface ShopMutationResponse {
  ok?: boolean;
  error?: string;
  cart: CartState;
  order?: {
    id: number;
    status: string;
    total: string;
    email: string;
    payment_provider?: string;
    payment_reference?: string;
  };
}

export interface ProductsData {
  products: CatalogProduct[];
  language?: string | null;
  languages?: string[];
}

export interface AssetManifest {
  version: string;
  static_url: string;
  fusion_render_first: boolean;
  enabled: boolean;
  webpack_enabled: boolean;
  webpack_bundle_dir: string;
  top: { preconnect?: string[]; fonts?: string[]; css?: string[]; inline_css?: string[] };
  bottom: { js?: string[]; inline_js?: string[] };
  fonts: string[];
  preconnect: string[];
}

// ── API Functions ──────────────────────────────────────────────────────────

export interface AuthStatus {
  authenticated: boolean;
  user: {
    email: string;
    display: string;
  } | null;
}

/** Fetch current auth status (backed by Django allauth session). */
export function fetchAuthStatus(): Promise<AuthStatus> {
  return fetchJSON<AuthStatus>('/apis/auth/status/');
}

/** Fetch unified asset manifest for frontend bundler integration. */
export function fetchAssets(): Promise<AssetManifest> {
  return fetchJSON<AssetManifest>('/apis/assets/');
}

/** Fetch site branding, social links, and footer content from Wagtail. */
export function fetchSiteSettings(): Promise<SiteSettings> {
  return fetchJSON<SiteSettings>('/apis/site/settings/');
}

/** Fetch main navigation from published Wagtail pages. */
export function fetchNavigation(language: LangCode = CONTENT_LANGUAGE, path?: string): Promise<NavigationData> {
  const params = new URLSearchParams();
  if (language !== 'en') params.set('lang', language);
  // The backend applies the page-path nav rules (e.g. no "Home" item on "/"),
  // so it needs to know which page this header is for.
  if (path) params.set('path', path);
  const query = params.toString() ? `?${params.toString()}` : '';
  return fetchJSON<NavigationData>(`/apis/navigation/${query}`);
}

/** Fetch the fragment contract (swap options + route → endpoint map). */
export function fetchFragmentContract(): Promise<FragmentContract> {
  return fetchJSON<FragmentContract>('/apis/fragments/');
}

/** Fetch backend editorial language metadata and translation coverage. */
export function fetchContentLanguages(): Promise<ContentLanguagesData> {
  return fetchJSON<ContentLanguagesData>('/apis/content/languages/');
}

/** Fetch contact methods + form info from Wagtail ContactPage. */
export function fetchContact(): Promise<ContactData> {
  return fetchJSON<ContactData>('/apis/contact/');
}

/** Fetch every live, non-hidden product with its editions (pricing tabs). */
export function fetchPricing(): Promise<PricingData> {
  return fetchJSON<PricingData>('/apis/pricing/');
}

/**
 * Fetch the multilingual Product snippet catalog (/apis/products/).
 *
 * The catalog-of-record for language filtering + unified-currency pricing:
 * each row carries ``language``/``price``/``currency`` and links to its
 * canonical product page via ``href`` (``detail_slug``). The products page
 * bridges this catalog into the Redux products slice so the grid's language
 * filter has real per-language rows to switch between (ProductPage cards
 * alone are all English).
 */
export function fetchProducts(): Promise<ProductsData> {
  return fetchJSON<ProductsData>('/apis/products/');
}

/** One brand-kit board: product card + brand story + resolved swatches. */
export interface BrandBoard {
  slug: string;
  title: string;
  href: string;
  logo_style?: string;
  tagline?: string;
  version?: string;
  status?: string;
  name?: string;
  role?: string;
  essence?: string;
  metaphor?: string;
  construction?: string;
  voice?: string;
  mark?: string;
  palette?: string[];
  swatches?: { token: string; style: string }[];
}

/** Fetch the brand kit boards — card + story + swatches, backend-resolved. */
export function fetchBrandBoards(): Promise<{ boards: BrandBoard[] }> {
  return fetchJSON<{ boards: BrandBoard[] }>('/apis/brand/');
}

/** Section heading lookup — block-level eyebrow/title/description by field. */
export function sectionHead(
  pageData: PageData | undefined,
  field: string,
): { eyebrow?: string; title?: string; description?: string } | undefined {
  return pageData?.sections?.find((section) => section.field === field);
}

// ── Course catalog (LMS contract, merged from structa-lms) ────────────────
// Backend-only: no seeded mirror. When the course API is unreachable the
// catalog pages render ContentError and getStaticPaths() returns no routes
// (same contract as operit-custom-platform) — never synthetic course rows.

/** Bump to invalidate Astro's build-time course cache when fixtures change. */
const COURSE_CONTENT_VERSION = '2026-08-08-medical-catalog-v2';

/** Fetch the published medical-research course catalog (paginated). */
export async function fetchCourseList(): Promise<CourseListData> {
  const firstPage = await fetchJSON<CourseListData>(`/api/courses/?page=1&per_page=100&content_version=${COURSE_CONTENT_VERSION}`);
  const pages = [firstPage];

  for (let page = 2; page <= firstPage.pagination.total_pages; page += 1) {
    pages.push(await fetchJSON<CourseListData>(`/api/courses/?page=${page}&per_page=100&content_version=${COURSE_CONTENT_VERSION}`));
  }

  return {
    data: pages.flatMap((page) => page.data),
    pagination: {
      ...firstPage.pagination,
      per_page: 100,
      total_pages: pages.length,
    },
  };
}

/** Fetch a single published course for the preview/detail page. */
export function fetchCourseDetail(slug: string): Promise<CourseDetail> {
  return fetchJSON<CourseDetail>(`/api/courses/${encodeURIComponent(slug)}/?content_version=${COURSE_CONTENT_VERSION}`);
}

/** Fetch full page data for a single page by slug. */
export function fetchPageData(slug: string, language: LangCode = CONTENT_LANGUAGE): Promise<PageData> {
  const query = language === 'en' ? '' : `?lang=${encodeURIComponent(language)}`;
  return fetchJSON<PageData>(`/apis/pages/${slug}/${query}`);
}

/** Fetch list of all published pages. */
export function fetchPageList(): Promise<PageListData> {
  return fetchJSON<PageListData>('/apis/pages/');
}

/**
 * Fetch the backend-rendered content fragment (HTML) for a page slug.
 *
 * The Wagtail/django-fusion backend is the single source of page content
 * (hero → sections → cta). The Astro shell only wraps this fragment in the
 * shared header/footer/SEO chrome — no page markup is duplicated client-side.
 * Returns plain HTML; request ``Accept: text/event-stream`` for the SSE road
 * (the same fragment streamed as a single ``fragment`` event).
 */
export async function fetchFragment(
  slug: string,
  language: LangCode = getStoredContentLanguage(),
  options: { embed?: string } = {},
): Promise<string> {
  const params = new URLSearchParams({ lang: language });
  if (options.embed) params.set('embed', options.embed);
  const query = `?${params.toString()}`;
  const url = `${API_BASE}/fragment/pages/${slug}/${query}`;
  const res = await fetch(url, {
    credentials: 'include',
    headers: { Accept: 'text/html', 'Accept-Language': language },
  });
  if (!res.ok) {
    throw new Error(`Fragment ${slug} returned ${res.status}`);
  }
  return res.text();
}

// ── Caching helpers (build-time dedup for SSG, TTL for dev-server HMR) ─────

const cache = new Map<string, { data: unknown; ts: number }>();
// During `astro build` all pages compile sequentially in a single process,
// so the cache eliminates duplicate fetches. During `astro dev` the TTL
// ensures fresh data on hot-reload without hammering the backend.
const TTL = import.meta.env.DEV ? 30_000 : Infinity; // 30s dev, infinite build

async function fetchCached<T>(key: string, fetcher: () => Promise<T>): Promise<T> {
  const cached = cache.get(key);
  if (cached && Date.now() - cached.ts < TTL) {
    return cached.data as T;
  }
  const data = await fetcher();
  cache.set(key, { data, ts: Date.now() });
  return data;
}

export const cachedAssets = () => fetchCached('assets', fetchAssets);
export const cachedSiteSettings = () => fetchCached('settings', fetchSiteSettings);
export const cachedNavigation = (path?: string, language: LangCode = CONTENT_LANGUAGE) =>
  fetchCached(`navigation:${language}:${path ?? ''}`, () => fetchNavigation(language, path));
export const cachedContact = () => fetchCached('contact', fetchContact);
export const cachedPricing = () => fetchCached('pricing', fetchPricing);
export const cachedProducts = () => fetchCached('products', fetchProducts);
export const cachedBrandBoards = () => fetchCached('brand', fetchBrandBoards);

/**
 * Fetch the ecomm storefront payload (/apis/shop/).
 *
 * The published Product snippet cards (shop-shaped) plus the caller's cart
 * summary — the same Cart the server-rendered /components/ecomm/ views
 * mutate, so both roads always agree. Browser callers use the public API
 * origin via browserEndpoint(); the SSG build resolves the internal one.
 */
export function fetchShopData(): Promise<ShopData> {
  return fetchJSON<ShopData>('/apis/shop/');
}

/** Read the CSRF token the backend sets via ensure_csrf_cookie. */
function csrfToken(): string {
  if (typeof document === 'undefined') return '';
  return decodeURIComponent(document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] || '');
}

/**
 * Mutate the cart over the JSON road (POST /apis/ecomm/cart/).
 *
 * ``action``: ``add`` increments (min 1), ``set`` overwrites the line
 * quantity (0 removes), ``remove`` drops the line. The response carries the
 * fresh cart state — and the backend sets a session cookie on first write,
 * which is why credentials are always included.
 */
export async function mutateCart(
  action: 'add' | 'set' | 'remove',
  productId: number,
  quantity = 1,
  apiBase = '',
  courseId?: number,
): Promise<ShopMutationResponse> {
  const res = await fetch(`${apiBase}/apis/ecomm/cart/`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken(), Accept: 'application/json' },
    body: JSON.stringify(courseId ? { action, course_id: courseId, quantity } : { action, product_id: productId, quantity }),
  });
  if (!res.ok) {
    const payload = (await res.json().catch(() => ({}))) as { error?: string };
    throw new Error(payload.error || `cart ${action} failed with ${res.status}`);
  }
  return (await res.json()) as ShopMutationResponse;
}

/**
 * Add a learning course to the storefront cart — the same cart the product
 * shop uses, addressed server-side as a course line (unified catalog price).
 */
export async function addCourseToCart(courseId: number, quantity = 1, apiBase = ''): Promise<ShopMutationResponse> {
  const res = await fetch(`${apiBase}/apis/ecomm/cart/`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken(), Accept: 'application/json' },
    body: JSON.stringify({ action: 'add', course_id: courseId, quantity }),
  });
  if (!res.ok) {
    const payload = (await res.json().catch(() => ({}))) as { error?: string };
    throw new Error(payload.error || `course add failed with ${res.status}`);
  }
  return (await res.json()) as ShopMutationResponse;
}

/**
 * Capture the cart as a pending order (POST /apis/ecomm/checkout/).
 *
 * Mirrors the server-rendered checkout: Order(status=pending) + items, cart
 * cleared. Payment is completed separately — the contract stops at pending.
 */
export async function checkoutCart(email: string, apiBase = ''): Promise<ShopMutationResponse> {
  const res = await fetch(`${apiBase}/apis/ecomm/checkout/`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken(), Accept: 'application/json' },
    body: JSON.stringify({ email }),
  });
  const payload = (await res.json().catch(() => ({}))) as ShopMutationResponse;
  if (!res.ok) {
    throw new Error(payload.error || `checkout failed with ${res.status}`);
  }
  return payload;
}

export const cachedPageData = (slug: string, language: LangCode = CONTENT_LANGUAGE) =>
  fetchCached(`page:${slug}:${language}`, () => fetchPageData(slug, language));
export const cachedFragment = (
  slug: string,
  language: LangCode = CONTENT_LANGUAGE,
  options: { embed?: string } = {},
) =>
  fetchCached(`fragment:${slug}:${language}:${options.embed || ''}`, () =>
    fetchFragment(slug, language, options),
  );
export const cachedShopData = () => fetchCached('shop', fetchShopData);
export const cachedFragmentContract = () =>
  fetchCached('fragment-contract', fetchFragmentContract);

/**
 * Route → endpoint map from the contract, with a safe fallback.
 *
 * The footer/header render HTMX attributes from this; if the backend is
 * unreachable at build time the map is empty and every link keeps its plain
 * `href` (the site degrades to full navigations, never to broken links).
 */
export async function cachedFragmentRoutes(): Promise<Record<string, FragmentRoute>> {
  try {
    return (await cachedFragmentContract()).routes ?? {};
  } catch {
    return {};
  }
}

// ── Events: calendar, detail and registration ─────────────────────────────
// Contract: backend/apps/events/api.py, mounted at /apis/events/. The events
// pages read the index at build time (static, indexable) and the detail /
// checkout endpoints live at runtime so seats and payments are never stale.

export interface EventTicket {
  id: number;
  name: string;
  description: string;
  /** Decimal serialized as a string by the backend. */
  price: string;
  currency: string;
  capacity: number | null;
  seats_remaining: number | null;
  is_free: boolean;
  sales_open: boolean;
}

export interface EventAttendee {
  id?: number;
  first_name: string;
  last_name: string;
  email: string;
  role?: string;
  checked_in_at?: string | null;
  checked_in_by?: number | null;
}

export interface EventRegistration {
  id: number;
  status: 'pending' | 'confirmed' | 'waitlisted' | 'cancelled' | 'refunded' | string;
  event: string;
  event_slug?: string;
  event_title: string;
  event_start: string | null;
  event_end: string | null;
  event_location: string;
  ticket: string | null;
  quantity: number;
  unit_price: string;
  total: string;
  currency: string;
  contact_email: string;
  created_at: string;
  confirmed_at: string | null;
  attendees: EventAttendee[];
}

export interface EventDetail {
  id: string;
  slug: string;
  title: string;
  description: string;
  short_description?: string;
  /** Rich-text session description (editor-authored HTML). */
  body?: string;
  image?: string | null;
  event_type?: string;
  event_type_label?: string;
  location_mode?: string;
  location?: string;
  start_date?: string | null;
  end_date?: string | null;
  is_free?: boolean;
  is_online?: boolean;
  online_join_url?: string;
  timezone?: string;
  min_quantity?: number | null;
  seats_remaining?: number | null;
  capacity?: number | null;
  tickets?: EventTicket[];
  my_registration?: EventRegistration | null;
  authenticated?: boolean;
  providers?: string[];
}

export interface EventSummary {
  slug: string;
  title: string;
  short_description: string;
  description: string;
  event_type: string;
  event_type_label: string;
  location_mode: 'online' | 'in_person' | 'hybrid' | string;
  location: string;
  start_date: string | null;
  end_date: string | null;
  timezone: string;
  is_online: boolean;
  is_free: boolean;
  price: string | null;
  currency: string;
  seats_remaining: number | null;
  image?: string | null;
}

export interface EventFacet {
  value: string;
  label: string;
}

export interface EventListQuery {
  q?: string;
  type?: string;
  mode?: string;
  when?: 'upcoming' | 'past' | 'all';
  page?: number;
  per_page?: number;
}

export interface EventListResponse {
  results: EventSummary[];
  count: number;
  page: number;
  pages: number;
  per_page: number;
  filters: { q: string; type: string; mode: string; when: string };
  facets: { types: EventFacet[]; modes: EventFacet[] };
}

export interface EventPaymentHandle {
  provider: 'stripe' | 'paypal' | 'mock' | string;
  reference?: string;
  status?: string;
  client_secret?: string | null;
  publishable_key?: string | null;
  approval_url?: string | null;
  hosted_checkout_url?: string | null;
  return_url?: string | null;
}

export interface EventCheckoutResult {
  status?: string;
  registration: EventRegistration;
  payment?: EventPaymentHandle | null;
}

export interface EventRefundResult {
  registration: EventRegistration;
  refund?: { amount: string; currency: string; status: string } | null;
}

/** Typed failure carrying the backend's error ``code`` (``auth_required`` …). */
export class EventsApiFailure extends Error {
  readonly code: string;
  readonly status: number;

  constructor(message: string, code: string, status: number) {
    super(message);
    this.name = 'EventsApiFailure';
    this.code = code;
    this.status = status;
  }
}

function eventsEndpoint(path: string, forBrowser: boolean): string {
  if (!forBrowser) return `${API_BASE}${path}`;
  // Browser road: PUBLIC_BROWSER_API_URL when set (dev), same-origin otherwise.
  const base = (import.meta.env.PUBLIC_BROWSER_API_URL as string | undefined) ?? '';
  return `${base.replace(/\/+$/, '')}${path}`;
}

async function requestEventJSON<T>(
  path: string,
  init: RequestInit = {},
  forBrowser = true,
): Promise<T> {
  const res = await fetch(eventsEndpoint(path, forBrowser), {
    credentials: 'include',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
      'X-CSRFToken': csrfToken(),
    },
    ...init,
  });

  let payload: unknown = null;
  try {
    payload = await res.json();
  } catch {
    payload = null;
  }

  if (!res.ok) {
    const body = (payload ?? {}) as { error?: string; code?: string; message?: string; detail?: string };
    throw new EventsApiFailure(
      body.message || body.error || body.detail || `Request failed (${res.status})`,
      body.code || 'request_failed',
      res.status,
    );
  }
  return payload as T;
}

/** Search/filter the public event index (including the past archive). */
export function fetchEventList(query: EventListQuery = {}, forBrowser = false): Promise<EventListResponse> {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== null && value !== '' && value !== 0) {
      params.set(key, String(value));
    }
  }
  const qs = params.toString();
  return requestEventJSON<EventListResponse>(`/apis/events/${qs ? `?${qs}` : ''}`, {}, forBrowser);
}

/** Build-time index used by the static events pages. */
export const cachedEventList = (query: EventListQuery = {}) =>
  fetchCached(`events:list:${JSON.stringify(query)}`, () => fetchEventList(query));

/** Live event detail: seats left, ticket tiers, and this visitor's booking. */
export function fetchEventDetail(slug: string, forBrowser = true): Promise<EventDetail> {
  return requestEventJSON<EventDetail>(
    `/apis/events/${encodeURIComponent(slug)}/detail/`,
    {},
    forBrowser,
  );
}

/** Build-time detail used to prerender /events/<slug>/. */
export const cachedEventDetail = (slug: string) =>
  fetchCached(`events:detail:${slug}`, () =>
    fetchEventDetail(slug, false).catch(() => null),
  );

/** Open a registration (and a payment intent / approval URL when paid). */
export function checkoutEvent(
  slug: string,
  body: { ticket_id?: number | null; quantity?: number; provider?: string; attendees?: unknown[] },
): Promise<EventCheckoutResult> {
  return requestEventJSON<EventCheckoutResult>(
    `/apis/events/${encodeURIComponent(slug)}/checkout/`,
    { method: 'POST', body: JSON.stringify(body) },
  );
}

/** Settle a pending payment after the provider redirects back. */
export function confirmEventPayment(slug: string, reference = ''): Promise<{ registration: EventRegistration }> {
  return requestEventJSON(`/apis/events/${encodeURIComponent(slug)}/payment/confirm/`, {
    method: 'POST',
    body: JSON.stringify({ reference }),
  });
}

/** Cancel a registration, refunding through the provider when still in policy. */
export function refundRegistration(id: number): Promise<EventRefundResult> {
  return requestEventJSON<EventRefundResult>(`/apis/events/registrations/${id}/refund/`, {
    method: 'POST',
    body: JSON.stringify({}),
  });
}

export function cancelRegistration(id: number): Promise<EventRefundResult> {
  return requestEventJSON<EventRefundResult>(`/apis/events/registrations/${id}/cancel/`, {
    method: 'POST',
    body: JSON.stringify({ refund: true }),
  });
}

export interface ProfileRegistration {
  id: number;
  status: string;
  event: { slug: string; title: string; start_date: string | null; location?: string; is_online?: boolean };
  quantity: number;
  total: string;
  currency: string;
  created_at: string;
  tickets_purchased: number;
}

export interface RegistrationsPayload {
  upcoming: ProfileRegistration[];
  past: ProfileRegistration[];
}

/** The signed-in participant's registrations (profile surface). */
export function fetchMyRegistrations(): Promise<RegistrationsPayload> {
  return requestEventJSON<RegistrationsPayload>('/apis/events/registrations/');
}
