/**
 * Kanakku admin shell — admin-shell.js
 *
 * Handles topbar chrome init: language switcher, notifications bell,
 * sidebar active-state syncing, and any global micro-interactions.
 */

const KanakkuAdmin = (() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function initLanguageSwitcher() {
    const switcher = $('.kk-language-switcher');
    if (!switcher) return;

    const toggle = switcher.querySelector('[data-kk-language-toggle]');
    const menu = switcher.querySelector('[data-kk-language-menu]');
    if (!toggle || !menu) return;

    // Bootstrap dropdown delegation or custom toggle
    toggle.addEventListener('click', (e) => {
      e.preventDefault();
      menu.classList.toggle('show');
    });

    $$('[data-kk-language]', menu).forEach((item) => {
      item.addEventListener('click', () => {
        const lang = item.getAttribute('data-kk-language');
        if (lang) {
          document.documentElement.lang = lang;
          document.documentElement.dir =
            lang === 'ar' ? 'rtl' : 'ltr';
        }
        menu.classList.remove('show');
      });
    });

    // Close on outside click
    document.addEventListener('click', (e) => {
      if (!switcher.contains(e.target)) {
        menu.classList.remove('show');
      }
    });
  }

  function initNotifications() {
    const bell = $('.kk-notifications');
    if (!bell) return;

    const badge = bell.querySelector('[data-kk-notification-count]');
    const list = bell.querySelector('[data-kk-notification-list]');
    if (!list) return;

    const count = badge
      ? Number(badge.textContent.replace(/[^0-9]/g, '') || '0')
      : 0;

    $$('[data-kk-notification-mark-read]', list).forEach((btn) => {
      btn.addEventListener('click', () => {
        const item = btn.closest('[data-kk-notification]');
        if (item) item.remove();
        if (badge) {
          const next = Math.max(0, count - 1);
          badge.textContent = String(next);
        }
      });
    });

    $$('[data-kk-notification-delete-all]', list).forEach((btn) => {
      btn.addEventListener('click', () => {
        list.innerHTML = '';
        if (badge) badge.textContent = '0';
      });
    });

    $$('[data-kk-notification-view-all]', list).forEach((link) => {
      link.addEventListener('click', () => {
        // Navigate to the notification center page in the clone
        const href = link.getAttribute('href');
        if (href) window.location.href = href;
      });
    });
  }

  function syncSidebarActive() {
    const currentPath = window.location.pathname.replace(/\/index\.html$/, '').replace(/\/$/, '');
    $$('.kk-sidebar__item').forEach((item) => {
      const link = item.querySelector('a');
      if (!link) return;
      const href = link.getAttribute('href');
      if (!href) return;
      const target = href.replace(/\/index\.html$/, '').replace(/\/$/, '');
      if (currentPath === target || currentPath.includes(target)) {
        item.classList.add('active');
      } else {
        item.classList.remove('active');
      }
    });
  }

  function init() {
    initLanguageSwitcher();
    initNotifications();
    syncSidebarActive();
  }

  return { init };
})();

if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    KanakkuAdmin.init();
  });
}

export {};
