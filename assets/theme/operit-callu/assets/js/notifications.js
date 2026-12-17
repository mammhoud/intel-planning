/**
 * Kanakku notifications — notifications.js
 *
 * Handles the notification bell popover, mark-as-read, delete-all, and
 * view-all navigation. Kept separate from admin-shell so list pages can
 * also reuse the behavior without pulling in the whole shell.
 */

const KanakkuNotifications = (() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function openPanels(panel) {
    $$('.kk-notifications__panel').forEach((p) => {
      if (p !== panel) p.classList.remove('open');
    });
    panel.classList.toggle('open');
  }

  function initBell(container) {
    const badge = container.querySelector('[data-kk-notification-count]');
    const popover = container.querySelector('[data-kk-notification-popover]');
    if (!badge || !popover) return;

    const count = Number(badge.textContent.replace(/[^0-9]/g, '') || '0');

    const toggle = container.querySelector('[data-kk-notification-toggle]');
    if (toggle) {
      toggle.addEventListener('click', (e) => {
        e.stopPropagation();
        openPanels(popover);
      });
    }

    $$('[data-kk-notification-item]', popover).forEach((item) => {
      const markBtn = item.querySelector('[data-kk-notification-mark-read]');
      if (markBtn) {
        markBtn.addEventListener('click', () => {
          item.remove();
          if (badge) {
            badge.textContent = String(Math.max(0, count - 1));
          }
        });
      }

      const link = item.querySelector('a[href]');
      if (link) {
        link.addEventListener('click', () => {
          popover.classList.remove('open');
        });
      }
    });

    const deleteAll = popover.querySelector('[data-kk-notification-delete-all]');
    if (deleteAll) {
      deleteAll.addEventListener('click', () => {
        $$('[data-kk-notification-item]', popover).forEach((item) => item.remove());
        if (badge) badge.textContent = '0';
        popover.classList.remove('open');
      });
    }

    const viewAll = popover.querySelector('[data-kk-notification-view-all]');
    if (viewAll) {
      viewAll.addEventListener('click', () => {
        popover.classList.remove('open');
        if (viewAll.tagName === 'A') {
          window.location.href = viewAll.getAttribute('href');
        }
      });
    }

    // Close on outside click
    document.addEventListener('click', (e) => {
      if (!container.contains(e.target)) {
        popover.classList.remove('open');
      }
    });
  }

  function init() {
    $$('[data-kk-notification-container]').forEach(initBell);
  }

  return { init };
})();

if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    KanakkuNotifications.init();
  });
}

export {};
