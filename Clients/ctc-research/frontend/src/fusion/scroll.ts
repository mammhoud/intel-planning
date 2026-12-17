/**
 * Project scroll helpers.
 *
 * Replaces the missing `@fusion/modules/scroll` package with a small
 * client-side helper that:
 *  - implements smooth anchor scrolling for `#`-links (used by Header nav),
 *  - exposes a lightweight intersection observer for reveal-on-scroll
 *    hooks, and
 *  - keeps the previous public surface so `src/fusion/index.ts` keeps
 *    compiling against it.
 */

export interface ScrollRevealOptions {
  threshold?: number;
  rootMargin?: string;
}

export interface ScrollHandle {
  observe: (element: Element) => void;
  unobserve: (element: Element) => void;
}

/* ------------------------------------------------------------------ */
/* Smooth anchor scrolls (Header nav uses these).                     */
/* ------------------------------------------------------------------ */

function smoothScrollTo(target: HTMLElement, offset = 80): void {
  const rect = target.getBoundingClientRect();
  const top = window.scrollY + rect.top - offset;

  window.scrollTo({
    top,
    behavior: 'smooth',
  });
}

/* ------------------------------------------------------------------ */
/* Header anchor helper — keeps existing nav behaviour without the     */
/* missing @fusion module.                                             */
/* ------------------------------------------------------------------ */

export function scrollToAnchor(href: string, offset = 80): void {
  const id = href.split('#')[1];
  if (!id) return;

  const target = document.getElementById(id);
  if (target) smoothScrollTo(target, offset);
}

/* ------------------------------------------------------------------ */
/* Scroll reveal — lightweight IO wrapper for reveal-on-scroll hooks.  */
/* ------------------------------------------------------------------ */

let _io: IntersectionObserver | null = null;

function ioFor(options: ScrollRevealOptions): IntersectionObserver {
  if (!_io) {
    _io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            _io?.unobserve(entry.target);
          }
        }
      },
      {
        threshold: options.threshold ?? 0.1,
        rootMargin: options.rootMargin ?? '0px 0px -40px 0px',
      }
    );
  }
  return _io;
}

export function initScrollReveal(selector = '[data-reveal]'): ScrollHandle {
  const elements = document.querySelectorAll<Element>(selector);
  for (const element of elements) {
    ioFor({}).observe(element);
  }

  return {
    observe(element: Element) {
      ioFor({}).observe(element);
    },
    unobserve(element: Element) {
      _io?.unobserve(element);
    },
  };
}

export function initSmoothAnchors(offset = 80): void {
  const links = document.querySelectorAll<HTMLAnchorElement>('a[href^="#"]');
  for (const link of links) {
    link.addEventListener('click', (event) => {
      const href = link.getAttribute('href');
      if (!href || href === '#') return;

      const id = href.slice(1);
      const target = document.getElementById(id);
      if (!target) return;

      event.preventDefault();
      smoothScrollTo(target, offset);
    });
  }
}
