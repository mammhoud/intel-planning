/**
 * Project GSAP motion module.
 *
 * Replaces the missing `@fusion/modules/motion` package with a small
 * project-local helper that lazily drives GSAP animations for
 * `[data-gsap]` hooks on the page. Only activates when GSAP is present
 * (the project ships it as a static dependency), and degrades gracefully
 * when it isn't.
 */

export function initFusionMotion(): void {
  if (typeof window === 'undefined') return;

  try {
    // GSAP may already be loaded by the project's static build. If not, this
    // module is a no-op — animation behaviour is not required for the page
    // to be functional.
    const g = (window as { gsap?: { from: (target: string | Element | ArrayLike<Element>, vars: Record<string, unknown>) => unknown } }).gsap;
    if (!g) return;

    // Lazy reveal for [data-gsap] elements.
    const hooks = document.querySelectorAll<HTMLElement>('[data-gsap]');
    for (const hook of hooks) {
      const delay = Number(hook.getAttribute('data-gsap-delay') ?? 0);
      const duration = Number(hook.getAttribute('data-gsap-duration') ?? 0.6);

      g.from(hook, {
        opacity: 0,
        y: 24,
        duration,
        delay,
        ease: 'power2.out',
        onComplete() {
          hook.classList.add('is-visible');
        },
      });
    }
  } catch {
    // GSAP not available — animation is optional.
  }
}
