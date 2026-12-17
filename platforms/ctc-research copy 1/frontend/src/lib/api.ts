/**
 * Operit Custom Platform Research API client — fetches all data from the Wagtail/django-fusion backend.
 *
 * Every piece of content (branding, navigation, page data, contact info,
 * footer links) comes from the backend via these endpoints. No content is
 * hardcoded in the frontend — site.ts holds only config (URLs, keys).
 * An empty API base uses the current host, which lets the same static build
 * work behind both the apex and www structa.cloud hostnames.
 *
 * Backend endpoints (see apps/pages/api.py):
 *   GET /apis/site/settings/   — branding, social links, footer
 *   GET /apis/navigation/      — nav links from published pages
 *   GET /apis/contact/         — contact methods + form
 *   GET /apis/content/media/   — restored legacy archive media manifest
 *   GET /apis/pages/<slug>/    — full page data (JSON)
 *   GET /apis/pages/           — page list
 */

/** Base URL for the Django backend. Set PUBLIC_FUSION_API_URL env var to override. */
import { asArray, asBoolean, asOneOf, asRecord, isRecord } from './guards';

const browserApiBase = (import.meta.env.PUBLIC_FUSION_API_URL as string | undefined) || '';
const buildApiBase = (import.meta.env.PUBLIC_BUILD_API_URL as string | undefined) || 'https://structa.cloud';

export const SUPPORTED_LANGUAGE_CODES = ['en', 'sv', 'fr', 'de', 'es', 'ar', 'pt-br'] as const;
export type LanguageCode = (typeof SUPPORTED_LANGUAGE_CODES)[number];
export const CONTENT_LANGUAGE: LanguageCode = (() => {
  const requested = import.meta.env.PUBLIC_CONTENT_LANGUAGE as string | undefined;
  return SUPPORTED_LANGUAGE_CODES.includes(requested as LanguageCode)
    ? (requested as LanguageCode)
    : 'en';
})();

export const LANGUAGE_STORAGE_KEY = 'ctc_lang';

/** Read the same language preference written by LanguageSwitcher. */
export function getStoredContentLanguage(fallback: LanguageCode = CONTENT_LANGUAGE): LanguageCode {
  if (typeof window === 'undefined') return fallback;
  try {
    const stored = window.sessionStorage.getItem(LANGUAGE_STORAGE_KEY)
      || window.localStorage.getItem(LANGUAGE_STORAGE_KEY)
      || document.cookie.match(/(?:^|; )django_language=([^;]+)/)?.[1];
    return SUPPORTED_LANGUAGE_CODES.includes(stored as LanguageCode)
      ? (stored as LanguageCode)
      : fallback;
  } catch {
    return fallback;
  }
}

function languageQuery(language: LanguageCode): string {
  return `?lang=${encodeURIComponent(language)}`;
}

// Astro runs these fetches at build time for SSG pages. Keep browser requests
// same-origin for dual-host deployment, but give Node an absolute URL so the
// built HTML can include the reloaded Wagtail content instead of silently
// falling back when fetch() receives a relative path.
export const API_BASE: string = import.meta.env.SSR ? buildApiBase : browserApiBase;

const PAGE_LIST_FIELDS = [
  'mission_values', 'skills', 'stats', 'features', 'testimonials', 'pricing', 'faq',
  'projects', 'services', 'process', 'blog', 'editions', 'snippets', 'products',
  'contact', 'team_members', 'gallery', 'counters', 'methods', 'events',
] as const;

/** Normalize list/object fields so a malformed CMS response cannot crash a component. */
function normalizePageData(value: unknown): PageData {
  const data = asRecord(value);
  const normalized: Record<string, unknown> = { ...data };
  for (const key of PAGE_LIST_FIELDS) normalized[key] = asArray(data[key]);

  normalized.tech = asArray(data.tech).filter((item): item is string => typeof item === 'string');
  normalized.home_chrome = asRecord(data.home_chrome);
  normalized.seo = asRecord(data.seo);

  const hero = asRecord(data.hero);
  if (Object.keys(hero).length) {
    const slider = asRecord(hero.slider);
    normalized.hero = {
      ...hero,
      slides: asArray(hero.slides).filter(isRecord),
      slider: {
        ...slider,
        slides: asArray(slider.slides).filter(isRecord),
      },
    };
  }

  const cta = asRecord(data.cta);
  if (Object.keys(cta).length) normalized.cta = cta;

  return normalized as unknown as PageData;
}

/** Normalize theme/footer response fields used directly in layouts. */
function normalizeSiteSettings(value: unknown): SiteSettings {
  const settings = asRecord(value);
  return {
    ...settings,
    theme_preset: asOneOf(settings.theme_preset, ['clinical', 'editorial', 'high-contrast'] as const, 'clinical'),
    theme_css_light: asRecord(settings.theme_css_light) as Record<string, string>,
    theme_css_dark: asRecord(settings.theme_css_dark) as Record<string, string>,
    social_links: asArray(settings.social_links).filter(isRecord) as unknown as SocialLink[],
    footer_link_groups: asArray(settings.footer_link_groups).filter(isRecord) as unknown as FooterLinkGroup[],
    nav_show_home: asBoolean(settings.nav_show_home, true),
    nav_show_contact: asBoolean(settings.nav_show_contact, true),
    chat_enabled: asBoolean(settings.chat_enabled, false),
  } as SiteSettings;
}

async function fetchJSON<T>(path: string, language: LanguageCode = getStoredContentLanguage()): Promise<T> {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    credentials: 'include',
    headers: {
      Accept: 'application/json',
      'Accept-Language': language,
    },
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
  theme_preset: 'clinical' | 'editorial' | 'high-contrast';
  theme_css_light: Record<string, string>;
  theme_css_dark: Record<string, string>;
  primary_color: string;
  accent_color: string;
  meta_description: string;
  meta_keywords: string;
  meta_author: string;
  og_type: string;
  og_image_url: string | null;
  twitter_handle: string;
  robots: string;
  canonical_url: string;
  analytics_provider: string;
  google_tag_manager_id: string;
  google_analytics_id: string;
  nav_show_home: boolean;
  nav_show_contact: boolean;
  nav_cta_label: string;
  nav_cta_url: string;
  header_motion?: 'float' | 'reveal' | 'still';
  footer_description: string;
  footer_address: string;
  footer_phone: string;
  footer_email: string;
  footer_copyright: string;
  newsletter_prompt: string;
  google_play_url: string;
  apple_store_url: string;
  privacy_policy_url: string;
  terms_of_use_url: string;
  chat_enabled: boolean;
  chat_provider: string;
  chat_widget_id: string;
  social_links: SocialLink[];
  footer_link_groups: FooterLinkGroup[];
  outcome_framework?: {
    title: string;
    subtitle: string;
    outcomes: { title: string; description: string }[];
  };
}

export interface NavItem {
  label: string;
  href: string;
  active?: boolean;
  /** Dropdown subpages (curated about/team/services organization) — empty for leaf items. */
  children?: { label: string; href: string; active?: boolean }[];
}

export interface NavigationData {
  nav_items: NavItem[];
  language?: LanguageCode;
  available_languages?: LanguageCode[];
  default_language?: LanguageCode;
}

export interface ContentLanguage {
  code: LanguageCode;
  name: string;
  native: string;
  dir: 'ltr' | 'rtl';
  flag?: string;
}

export interface ContentLanguagesData {
  languages: ContentLanguage[];
  coverage: Record<string, number>;
  ui_languages?: string[];
  language?: LanguageCode;
  default_language?: LanguageCode;
  session_key?: string;
  cookie_name?: string;
}

export interface MediaManifestItem {
  src: string;
  alt: string;
  caption: string;
  category: string;
  media_type: 'image' | 'video';
  source_name: string;
}

export interface MediaManifestData {
  version: number;
  site: string;
  archive_root: string;
  logos: { name: string; path: string; alt: string }[];
  items: MediaManifestItem[];
  available: number;
  total: number;
}

export interface ContactMethod {
  type: string;
  label: string;
  value: string;
  href: string;
}

export interface ContactFormField {
  field_type: string;
  name: string;
  label: string;
  placeholder?: string;
  help_text?: string;
  required?: boolean;
  choices?: string[];
}

export interface ContactData {
  title: string;
  description: string;
  methods: ContactMethod[];
  form_title: string;
  form_description: string;
  button_text?: string;
  success_message?: string;
  error_message?: string;
  fields?: ContactFormField[];
}

export interface TeamMember {
  name: string;
  position: string;
  bio?: string;
  photo?: { id: number; title: string; url?: string } | null;
  linkedin?: string;
  twitter?: string;
  facebook?: string;
  email?: string;
  phone?: string;
  skills?: { name: string; percentage: number }[];
  order?: number;
}

export interface GalleryItem {
  media_type: 'image' | 'video';
  image?: {
    image?: { id: number; title: string; url?: string };
    alternative_text?: string;
  };
  video?: { embed_url?: string };
  caption?: string;
  category?: string;
  featured?: boolean;
}

export interface Counter {
  type?: string;
  icon_class?: string;
  number?: number;
  label?: string;
}

export interface EventItem {
  /** Slug of the event — the detail route is ``/events/<slug>/``. */
  slug?: string;
  id?: number | string;
  title: string;
  description?: string;
  short_description?: string;
  event_type?: string;
  event_type_label?: string;
  location?: string;
  timezone?: string;
  start_date?: string | null;
  end_date?: string | null;
  image?: string;
  is_online?: boolean;
  is_free?: boolean;
  seats_remaining?: number | null;
}

export interface PageData {
  id: number;
  slug: string;
  title: string;
  type: string;
  show_in_nav: boolean;
  seo_title: string;
  search_description: string;
  language?: LanguageCode;
  available_languages?: LanguageCode[];
  seo?: {
    title: string;
    description: string;
    keywords: string;
    author: string;
    og_type: string;
    og_image_url: string | null;
    twitter_handle: string;
    robots: string;
    canonical_url: string;
  };
  /** About page: mission & values (Wagtail facts → mission block). */
  mission_values?: { title: string; text: string }[];
  mission_title?: string;
  mission_subtitle?: string;
  mission_intro?: string;
  /** About page: capabilities (Wagtail facts → skills block). */
  skills?: { icon_class?: string; icon?: string; title: string; description?: string }[];
  skills_title?: string;
  skills_subtitle?: string;
  skills_intro?: string;
  hero?: {
    badge?: string;
    title?: string;
    accent?: string;
    subtitle?: string;
    primary_cta?: { label: string; href: string; style?: string } | null;
    secondary_cta?: { label: string; href: string; style?: string } | null;
    trusted_by?: string;
    /** CMS-driven home slider contract (variant + shared controls + slides). */
    slider?: {
      variant?: 'editorial' | 'immersive' | 'compact';
      loop?: boolean;
      autoplay?: boolean;
      autoplay_interval?: number;
      show_navigation?: boolean;
      show_dots?: boolean;
      per_view?: 1 | 2 | 3;
      slides?: {
        image?: string;
        alt?: string;
        subtitle?: string;
        title?: string;
        description?: string;
        button_text?: string;
        button_link?: string;
      }[];
    };
    /** Wagtail home head.slider slides (image, subtitle, title, description, CTA). */
    slides?: {
      image?: string;
      alt?: string;
      subtitle?: string;
      title?: string;
      description?: string;
      alignment?: 'left' | 'center' | 'right';
      button_text?: string;
      button_link?: string;
      video_url?: string;
    }[];
  };
  cta?: {
    title?: string;
    subtitle?: string;
    primary_cta?: { label: string; href: string; style?: string } | null;
    secondary_cta?: { label: string; href: string; style?: string } | null;
  };
  /** HomePage.home_chrome — CMS section heads/panels (localized per locale). */
  home_chrome?: Record<string, any>;
  body?: string;
  stats?: Record<string, any>[];
  features?: Record<string, any>[];
  testimonials?: Record<string, any>[];
  pricing?: Record<string, any>[];
  faq?: Record<string, any>[];
  projects?: Record<string, any>[];
  services?: Record<string, any>[];
  process?: Record<string, any>[];
  blog?: Record<string, any>[];
  tech?: string[];
  editions?: Record<string, any>[];
  snippets?: Record<string, any>[];
  products?: { title: string; slug: string; tagline: string; href: string }[];
  contact?: Record<string, any>[];
  // Seeded blocks the Astro shell renders directly (see landing_api.py):
  team_members?: TeamMember[];
  team_title?: string;
  team_subtitle?: string;
  gallery?: GalleryItem[];
  counters?: Counter[];
  methods?: string[];
  experience_description?: string;
  video_link?: string;
  events?: EventItem[];
  // Blog post meta (BlogPostPage detail pages)
  category?: string;
  post_date?: string;
  read_time?: string;
  excerpt?: string;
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
  language?: LanguageCode;
  available_languages?: LanguageCode[];
}

export interface PublicationItem {
  id: number;
  title: string;
  slug: string;
  abstract: string;
  authors: string;
  category: string;
  language: LanguageCode;
  published_at: string | null;
  external_url: string;
}

export interface PublicationListData {
  documents: PublicationItem[];
  total: number;
  language: LanguageCode;
  guidance: {
    title: string;
    body: string;
    steps: string[];
  };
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

/** Fetch unified asset manifest for frontend bundler integration. */
export function fetchAssets(): Promise<AssetManifest> {
  return fetchJSON<AssetManifest>('/apis/assets/');
}

/** Fetch site branding, social links, and footer content from Wagtail. */
export async function fetchSiteSettings(): Promise<SiteSettings> {
  return normalizeSiteSettings(await fetchJSON<unknown>('/apis/site/settings/'));
}

/** Fetch main navigation from published Wagtail pages. */
export function fetchNavigation(language: LanguageCode = getStoredContentLanguage()): Promise<NavigationData> {
  return fetchJSON<NavigationData>(`/apis/navigation/${languageQuery(language)}`, language);
}

export function fetchContentLanguages(): Promise<ContentLanguagesData> {
  return fetchJSON<ContentLanguagesData>('/apis/content/languages/');
}

/** Fetch the restored legacy archive media pack for editorial website surfaces. */
export function fetchMediaManifest(): Promise<MediaManifestData> {
  return fetchJSON<MediaManifestData>('/apis/content/media/');
}

/** Fetch contact methods + form info from the localized Wagtail ContactPage. */
export function fetchContact(language: LanguageCode = getStoredContentLanguage()): Promise<ContactData> {
  return fetchJSON<ContactData>(`/apis/contact/${languageQuery(language)}`, language);
}

/**
 * Fetch full page data for a published page by slug.
 *
 * The CMS page index is authoritative for optional marketing pages. Checking it
 * first avoids turning an intentionally static Astro page (for example FAQ or
 * pricing) into a stream of expected 404s in the backend access log.
 */
const pageIndexPromises = new Map<LanguageCode, Promise<PageListData>>();
function fetchPublishedPageIndex(language: LanguageCode): Promise<PageListData> {
  const existing = pageIndexPromises.get(language);
  if (existing) return existing;
  // A backend that is still booting must not poison this cache: a rejected
  // promise would otherwise make every CMS-backed page fall back to its static
  // copy for the lifetime of the dev server. Delete the entry on failure so
  // the next request retries.
  const promise = fetchPageList(language).catch((error) => {
    pageIndexPromises.delete(language);
    throw error;
  });
  pageIndexPromises.set(language, promise);
  return promise;
}

export async function fetchPageData(
  slug: string,
  language: LanguageCode = getStoredContentLanguage(),
): Promise<PageData | undefined> {
  let pageIndex: PageListData;
  try {
    pageIndex = await fetchPublishedPageIndex(language);
  } catch {
    // A backend outage should leave the static page shell available without
    // issuing a second request that can only fail noisily.
    return undefined;
  }

  if (!pageIndex.pages.some((page) => page.slug === slug)) return undefined;

  return fetchJSON<unknown>(`/apis/pages/${slug}/${languageQuery(language)}`, language).then(normalizePageData);
}

/** Fetch list of all published pages for one Wagtail locale. */
export function fetchPageList(language: LanguageCode = getStoredContentLanguage()): Promise<PageListData> {
  return fetchJSON<PageListData>(`/apis/pages/${languageQuery(language)}`, language);
}

/** Fetch Wagtail-managed research documents for the active language. */
export function fetchPublications(language: LanguageCode = getStoredContentLanguage()): Promise<PublicationListData> {
  return fetchJSON<PublicationListData>(`/apis/research/publications/${languageQuery(language)}`, language);
}

/**
 * Evidara's standalone BlogPost model is served by the legacy REST road,
 * rather than the Wagtail page-data road used by the marketing shell.
 */
export interface BlogPostData {
  id: number;
  title: string;
  slug: string;
  content: string;
  excerpt: string;
  author: { name: string; id: number | null };
  published_date: string | null;
  featured_image_url: string | null;
  categories: { slug: string; name: string }[];
  tags: { slug: string; name: string }[];
  reading_time: number;
  likes_count: number;
  meta_description: string;
  related_posts: { title: string; slug: string; excerpt: string; featured_image_url: string | null }[];
}

export interface BlogPostListData {
  data: BlogPostData[];
  pagination: { page: number; per_page: number; total: number; total_pages: number };
}

/** Fetch Evidara's published standalone blog posts. */
export function fetchBlogPosts(): Promise<BlogPostListData> {
  return fetchJSON<BlogPostListData>('/api/blog/?per_page=100');
}

/** Fetch one Evidara standalone blog post by slug. */
export function fetchBlogPost(slug: string): Promise<BlogPostData> {
  return fetchJSON<BlogPostData>(`/api/blog/${encodeURIComponent(slug)}/`);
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
  // Added by API fix — tags and specializations on list view
  tags: string[];
  specializations: string[];
  categories: string[];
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

/** Fetch the published medical-research course catalog. */
const COURSE_CONTENT_VERSION = '2026-08-08-medical-catalog-v2';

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
export const cachedMediaManifest = () => fetchCached('media-manifest', fetchMediaManifest);
export const cachedSiteSettings = () => fetchCached('settings', fetchSiteSettings);
export const cachedNavigation = (language: LanguageCode = getStoredContentLanguage()) => fetchCached(`navigation:${language}`, () => fetchNavigation(language));
export const cachedContact = (language: LanguageCode = getStoredContentLanguage()) => fetchCached(`contact:${language}`, () => fetchContact(language));
export const cachedPageData = (slug: string, language: LanguageCode = getStoredContentLanguage()) => fetchCached(`page:${slug}:${language}`, () => fetchPageData(slug, language));
export const cachedCourseList = () => fetchCached('course-list', fetchCourseList);

// ── Events: detail + registration checkout ─────────────────────────────────
// The backend contract lives in ``apps/pages/events/api.py`` (serialize_ticket /
// serialize_registration / _event_payload) and is mounted under ``apis/events/``.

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
  first_name: string;
  last_name: string;
  email: string;
  role: string;
  checked_in_at: string | null;
  checked_in_by: number | null;
}

export interface EventRegistration {
  id: number;
  status: 'pending' | 'confirmed' | 'waitlisted' | 'cancelled' | 'refunded' | string;
  event: string;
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
  slug: string;
  title: string;
  description: string;
  short_description?: string;
  event_type?: string;
  event_type_label?: string;
  location?: string;
  start_date?: string | null;
  end_date?: string | null;
  is_free?: boolean;
  is_online?: boolean;
  /** Where confirmed attendees join an online event. */
  online_join_url?: string;
  timezone?: string;
  min_quantity?: number | null;
  max_quantity?: number | null;
  seats_remaining?: number | null;
  tickets?: EventTicket[];
  my_registration?: EventRegistration | null;
  authenticated?: boolean;
}

export interface EventPaymentHandle {
  provider: 'stripe' | 'paypal' | string;
  client_secret?: string | null;
  publishable_key?: string | null;
  approval_url?: string | null;
  hosted_checkout_url?: string | null;
  order_id?: string | null;
  return_url?: string | null;
  reference?: string | null;
}

export interface EventCheckoutResult {
  registration: EventRegistration;
  payment?: EventPaymentHandle | null;
}

export interface EventRefundResult {
  registration: EventRegistration;
  refund?: { amount: string; currency: string; status: string } | null;
}

/** Typed failure carrying the backend's ``code`` (``auth_required`` ...). */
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

async function requestEventJSON<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    credentials: 'include',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
      'X-CSRFToken': readCsrfToken(),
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
    const body = (payload ?? {}) as { error?: string; code?: string; detail?: string };
    throw new EventsApiFailure(
      body.error || body.detail || `Request failed (${res.status})`,
      body.code || 'request_failed',
      res.status,
    );
  }

  return payload as T;
}

function readCsrfToken(): string {
  if (typeof document === 'undefined') return '';
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
  return match ? decodeURIComponent(match[1]) : '';
}

/** Live event detail: seats left, ticket tiers, and this visitor's booking. */
export function fetchEventDetail(slug: string): Promise<EventDetail> {
  return requestEventJSON<EventDetail>(`/apis/events/${encodeURIComponent(slug)}/detail/`);
}

/** Open a registration (and a payment intent / PayPal order when paid). */
export function checkoutEvent(
  slug: string,
  body: { ticket_id?: number | null; quantity?: number; provider?: string; attendees?: unknown[] },
): Promise<EventCheckoutResult> {
  return requestEventJSON<EventCheckoutResult>(
    `/apis/events/${encodeURIComponent(slug)}/checkout/`,
    { method: 'POST', body: JSON.stringify(body) },
  );
}

/** Cancel a registration, refunding through the provider when still in policy. */
export function refundRegistration(id: number): Promise<EventRefundResult> {
  return requestEventJSON<EventRefundResult>(`/apis/events/registrations/${id}/refund/`, {
    method: 'POST',
    body: JSON.stringify({}),
  });
}

// ── Events: index (search, filters, archive) ───────────────────────────────
// Contract: ``apps/pages/events/views/api.py::events_list_view``.

export interface EventSummary {
  slug: string;
  title: string;
  short_description: string;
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

/** Search/filter the public event index (including the past archive). */
export function fetchEventList(query: EventListQuery = {}): Promise<EventListResponse> {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== null && value !== '' && value !== 0) {
      params.set(key, String(value));
    }
  }
  const queryString = params.toString();
  return requestEventJSON<EventListResponse>(`/apis/events/${queryString ? `?${queryString}` : ''}`);
}

// ── Events: the signed-in profile surface ──────────────────────────────────
// Contract: ``views/api.py::registrations_list_view`` and
// ``organizer_events_view``.

export interface ProfileRegistration {
  id: number;
  status: string;
  event: {
    id: string;
    slug: string;
    title: string;
    start_date: string | null;
    location?: string;
    is_online?: boolean;
  };
  quantity: number;
  total: string;
  created_at: string;
  tickets_purchased: number;
}

export interface RegistrationsPayload {
  upcoming: ProfileRegistration[];
  past: ProfileRegistration[];
}

export function fetchMyRegistrations(): Promise<RegistrationsPayload> {
  return requestEventJSON<RegistrationsPayload>('/apis/events/registrations/');
}

export function cancelRegistration(id: number): Promise<EventRefundResult> {
  return requestEventJSON<EventRefundResult>(`/apis/events/registrations/${id}/cancel/`, {
    method: 'POST',
    body: JSON.stringify({ refund: true }),
  });
}

export interface OrganizerPayload {
  can_organize: boolean;
  profile_type: string;
  events: EventSummary[];
}

export interface NewEventBody {
  title: string;
  description?: string;
  event_type?: string;
  start_date?: string;
  end_date?: string;
  location?: string;
  capacity?: number | null;
  is_free?: boolean;
  timezone?: string;
  online_join_url?: string;
  is_visible?: boolean;
}

/** What this account may organize, plus the events it already published. */
export function fetchOrganizerEvents(): Promise<OrganizerPayload> {
  return requestEventJSON<OrganizerPayload>('/apis/events/organizer/');
}

/** Create an event from the profile panel (organizer profile types only). */
export function createOrganizerEvent(
  body: NewEventBody,
): Promise<{ event: EventSummary; can_organize: boolean }> {
  return requestEventJSON(`/apis/events/organizer/`, {
    method: 'POST',
    body: JSON.stringify(body),
  });
}

/** Analytics for one event (organizer or staff only). */
export interface EventAnalytics {
  event: { id: string; slug: string; title: string; status: string };
  totals: { views: number; checkout_starts: number; registrations: number; revenue: string };
  conversion: { view_to_checkout: number; checkout_to_registration: number };
  by_day: Array<{
    date: string;
    views: number;
    checkout_starts: number;
    registrations: number;
    revenue: string;
  }>;
}

export function fetchEventAnalytics(slug: string): Promise<EventAnalytics> {
  return requestEventJSON<EventAnalytics>(
    `/apis/events/organizer/${encodeURIComponent(slug)}/analytics/`
  );
}

/** Organizer lifecycle action on an event: submit / cancel / duplicate. */
export interface OrganizerEventAction {
  action: 'submit' | 'cancel' | 'duplicate';
  refund_paid?: boolean;
}

export function organizerEventAction(
  slug: string,
  action: 'submit' | 'cancel' | 'duplicate',
  extra?: Record<string, unknown>,
): Promise<{ event: EventSummary; status: string }> {
  return requestEventJSON(`/apis/events/organizer/${encodeURIComponent(slug)}/`, {
    method: 'POST',
    body: JSON.stringify({ action, ...extra }),
  });
}

/** Check in an attendee for a registration (organizer or staff only). */
export function checkInAttendee(
  registrationId: number,
  attendeeId?: number,
): Promise<{ status: string; message: string; attendee: { id: number; first_name: string; last_name: string; checked_in_at: string } }> {
  return requestEventJSON(
    `/apis/events/registrations/${registrationId}/check-in/`,
    {
      method: 'POST',
      body: JSON.stringify(attendeeId ? { attendee_id: attendeeId } : {}),
    }
  );
}
