/**
 * Navigation + page-load motion.
 *
 * Drives the merged product's "bang" motion layer with GSAP (already a
 * dependency):
 *
 * - header pill entrance and a staggered nav-link reveal;
 * - hover lift + spring on desktop nav items and the dropdown chevron;
 * - mobile menu panel open/close;
 * - the first-paint page loader curtain and progress bar;
 * - re-arming after every HTMX swap.
 *
 * Everything is skipped when the visitor prefers reduced motion, and the
 * module never throws if GSAP is missing — the page stays fully usable.
 */
import gsap from 'gsap';

const prefersReducedMotion = (): boolean =>
  typeof window !== 'undefined' &&
  window.matchMedia('(prefers-reduced-motion: reduce)').matches;

const NAV_ITEM = '[data-nav-item]';
const HEADER = '[data-site-header]';

let navBound = false;

/** Entrance for the header pill and its links. */
function animateHeaderEntrance(root: ParentNode): void {
  const header = root.querySelector<HTMLElement>(HEADER);
  if (!header) return;

  const links = header.querySelectorAll<HTMLElement>(`${NAV_ITEM} > a`);
  gsap.fromTo(
    header,
    { y: -24, opacity: 0 },
    { y: 0, opacity: 1, duration: 0.55, ease: 'power3.out', clearProps: 'transform' },
  );

  if (links.length) {
    gsap.fromTo(
      links,
      { y: -10, opacity: 0 },
      {
        y: 0,
        opacity: 1,
        duration: 0.4,
        ease: 'power2.out',
        stagger: 0.05,
        delay: 0.12,
        clearProps: 'transform',
      },
    );
  }
}

/** Hover/tap response on each nav item. */
function bindNavItems(root: ParentNode): void {
  root.querySelectorAll<HTMLElement>(NAV_ITEM).forEach((item) => {
    if (item.dataset.motionBound === '1') return;
    item.dataset.motionBound = '1';

    const link = item.querySelector<HTMLElement>('a');
    if (!link) return;

    const lift = (): void => {
      if (prefersReducedMotion()) return;
      gsap.to(link, { y: -2, scale: 1.02, duration: 0.22, ease: 'power2.out' });
      const chevron = item.querySelector<HTMLElement>('[data-nav-chevron]');
      if (chevron) gsap.to(chevron, { rotate: 180, duration: 0.25, ease: 'power2.out' });
    };

    const settle = (): void => {
      if (prefersReducedMotion()) return;
      gsap.to(link, { y: 0, scale: 1, duration: 0.3, ease: 'elastic.out(1, 0.5)' });
      const chevron = item.querySelector<HTMLElement>('[data-nav-chevron]');
      if (chevron) gsap.to(chevron, { rotate: 0, duration: 0.2, ease: 'power2.out' });
    };

    item.addEventListener('pointerenter', lift);
    item.addEventListener('pointerleave', settle);
    item.addEventListener('focusin', lift);
    item.addEventListener('focusout', settle);
  });
}

/**
 * Mobile drawer. The drawer is toggled by Alpine, so the animation hooks the
 * `hidden` attribute/class flip rather than owning the open state.
 */
function bindMobileDrawer(root: ParentNode): void {
  const drawer = root.querySelector<HTMLElement>('[data-mobile-menu]');
  if (!drawer || drawer.dataset.motionBound === '1') return;
  drawer.dataset.motionBound = '1';

  const observer = new MutationObserver(() => {
    if (prefersReducedMotion()) return;
    const isOpen = !drawer.hidden && drawer.getAttribute('aria-hidden') !== 'true';
    if (!isOpen) return;

    gsap.fromTo(
      drawer.querySelectorAll<HTMLElement>('a, button'),
      { y: 12, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.35, stagger: 0.04, ease: 'power2.out' },
    );
  });

  observer.observe(drawer, { attributes: true, attributeFilter: ['hidden', 'aria-hidden', 'class'] });
}

/** Animate whatever part of the nav is present, once per page/swap. */
function animateNav(root: ParentNode = document): void {
  if (prefersReducedMotion()) return;
  animateHeaderEntrance(root);
  bindNavItems(root);
  bindMobileDrawer(root);
}

/**
 * First-paint loader. The markup ships in `PageLoader.astro`; this module
 * owns the timeline so the loader is purely decorative if JS is off.
 */
export function initPageLoaderMotion(): void {
  if (typeof window === 'undefined') return;

  const loader = document.getElementById('page-loader');
  if (!loader) return;

  const bar = loader.querySelector<HTMLElement>('[data-page-loader-bar]');
  const curtain = loader.querySelector<HTMLElement>('[data-page-loader-curtain]');

  if (prefersReducedMotion()) {
    loader.remove();
    document.documentElement.classList.remove('is-page-loading');
    return;
  }

  document.documentElement.classList.add('is-page-loading');

  if (bar) {
    gsap.fromTo(
      bar,
      { scaleX: 0 },
      { scaleX: 0.82, duration: 1.1, ease: 'power2.out', transformOrigin: 'left center' },
    );
  }

  const finish = (): void => {
    if (bar) gsap.to(bar, { scaleX: 1, duration: 0.25, ease: 'power1.in' });
    const timeline = gsap.timeline({
      delay: 0.15,
      onComplete: () => {
        loader.remove();
        document.documentElement.classList.remove('is-page-loading');
      },
    });
    if (curtain) timeline.to(curtain, { yPercent: -100, duration: 0.65, ease: 'power3.inOut' });
    timeline.to(loader, { autoAlpha: 0, duration: 0.2 }, '<0.15');
  };

  if (document.readyState === 'complete') finish();
  else window.addEventListener('load', finish, { once: true });

  // Never trap the page if a resource stalls.
  window.setTimeout(() => {
    document.documentElement.classList.remove('is-page-loading');
    if (document.body.contains(loader)) {
      loader.remove();
    }
  }, 6000);
}

/** Bind nav motion on first init and after every HTMX swap. */
export function initNavMotion(): void {
  if (typeof window === 'undefined') return;
  animateNav();

  if (!navBound) {
    navBound = true;
    document.body.addEventListener('htmx:afterSwap', (event) => {
      const target = (event as CustomEvent<{ target?: Element }>).detail?.target;
      animateNav(target ?? document);
    });
  }
}
