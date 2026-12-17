/**
 * Kanakku dashboard widgets — dashboard-widgets.js
 *
 * Converts placeholder dashboard markup into interactive widgets where the
 * data is available from a JS data layer or server-rendered HTML.
 *
 * This module is intentionally data-agnostic: it expects the page to expose
 * a window.__kkDashboard or to read values out of the server-rendered HTML.
 */

const KanakkuDashboard = (() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function formatCurrency(value, currencySymbol = '$') {
    if (value == null || isNaN(value)) return '—';
    return `${currencySymbol}${Number(value).toLocaleString(undefined, {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;
  }

  function formatPercent(value) {
    if (value == null || isNaN(value)) return '—';
    return `${Number(value).toFixed(1)}%`;
  }

  function formatRelativeTime(dateString) {
    if (!dateString) return '—';
    const then = new Date(dateString);
    if (isNaN(then.getTime())) return dateString;
    const diff = Date.now() - then.getTime();
    const minutes = Math.floor(diff / 60000);
    if (minutes < 1) return 'Just now';
    if (minutes < 60) return `${minutes} min ago`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `${hours} hr ago`;
    const days = Math.floor(hours / 24);
    return `${days} day${days === 1 ? '' : 's'} ago`;
  }

  function refreshStatCard(card) {
    const valueEl = card.querySelector('[data-kk-stat-value]');
    const labelEl = card.querySelector('[data-kk-stat-label]');
    const changeEl = card.querySelector('[data-kk-stat-change]');
    if (!valueEl || !labelEl) return;

    const dataset = card.dataset;
    const rawValue = dataset.kkValue ? Number(dataset.kkValue) : null;
    const currency = dataset.kkCurrency || '$';

    valueEl.textContent = formatCurrency(rawValue, currency);
    labelEl.textContent = labelEl.textContent || dataset.kkLabel || '';

    if (changeEl) {
      const change = dataset.kkChange ? Number(dataset.kkChange) : null;
      if (change != null) {
        const sign = change >= 0 ? '+' : '';
        changeEl.textContent = `${sign}${formatPercent(change)}`;
        changeEl.className =
          `kk-stat-card__change ${change >= 0 ? 'text-success' : 'text-danger'}`;
      }
    }
  }

  function refreshRevenueOverview() {
    const container = $('.kk-revenue-overview');
    if (!container) return;

    const data = window.__kkDashboard?.revenue;
    if (!data) {
      // Fall back to server-rendered year headings
      return;
    }

    const years = container.querySelectorAll('[data-kk-year]');
    years.forEach((yearEl) => {
      const year = yearEl.getAttribute('data-kk-year');
      const stats = data[year];
      if (!stats) return;

      const totalEl = yearEl.querySelector('[data-kk-total]');
      const changeEl = yearEl.querySelector('[data-kk-change]');
      if (totalEl) totalEl.textContent = formatCurrency(stats.total, '$');
      if (changeEl && stats.change != null) {
        const sign = stats.change >= 0 ? '+' : '';
        changeEl.textContent = `${sign}${formatPercent(stats.change)}`;
        changeEl.className =
          `kk-stat-card__change ${stats.change >= 0 ? 'text-success' : 'text-danger'}`;
      }
    });
  }

  function refreshInvoiceOverview() {
    const container = $('.kk-invoice-overview');
    if (!container) return;

    const data = window.__kkDashboard?.invoices;
    if (!data) return;

    const rows = container.querySelectorAll('[data-kk-invoice-stat]');
    rows.forEach((row) => {
      const key = row.getAttribute('data-kk-invoice-stat');
      const value = data[key];
      const label = row.querySelector('[data-kk-label]');
      const valueEl = row.querySelector('[data-kk-value]');
      const pctEl = row.querySelector('[data-kk-percent]');

      if (label) label.textContent = label.textContent || key;
      if (valueEl && value != null) {
        valueEl.textContent = value.toLocaleString();
      }
      if (pctEl && data[key + 'Pct'] != null) {
        const sign = data[key + 'Pct'] >= 0 ? '+' : '';
        pctEl.textContent = `${sign}${formatPercent(data[key + 'Pct'])}`;
        pctEl.className =
          `kk-stat-card__change ${data[key + 'Pct'] >= 0 ? 'text-success' : 'text-danger'}`;
      }
    });
  }

  function refreshPaymentDistribution() {
    const container = $('.kk-payment-distribution');
    if (!container) return;

    const data = window.__kkDashboard?.paymentMethods;
    if (!data || !container) return;

    const list = container.querySelector('[data-kk-payment-list]');
    if (!list) return;

    list.innerHTML = '';
    Object.entries(data).forEach(([method, stats]) => {
      const item = document.createElement('div');
      item.className = 'kk-payment-distribution__item';
      item.innerHTML = `
        <div class="kk-payment-distribution__header">
          <span>${method}</span>
          <span class="kk-payment-distribution__count">${stats.count ?? 0} transactions</span>
        </div>
        <div class="kk-payment-distribution__bar">
          <div
            class="kk-payment-distribution__fill"
            style="width: ${stats.percent ?? 0}%; background: var(--bs-primary-color)"
          ></div>
        </div>
        <div class="kk-payment-distribution__percent">${(stats.percent ?? 0).toFixed(0)}%</div>
      `;
      list.appendChild(item);
    });
  }

  function refreshActivityFeed() {
    const feed = $('.kk-activity');
    if (!feed) return;

    const data = window.__kkDashboard?.activity;
    if (!data) return;

    const list = feed.querySelector('[data-kk-activity-list]');
    if (!list) return;

    list.innerHTML = '';
    data.forEach((item) => {
      const row = document.createElement('div');
      row.className = 'kk-activity__item';
      row.innerHTML = `
        <div class="kk-activity__avatar">${item.initials ?? '—'}</div>
        <div class="kk-activity__body">
          <div class="kk-activity__text">${item.text}</div>
          <div class="kk-activity__meta">
            ${item.actor} · ${formatRelativeTime(item.time)}
          </div>
        </div>
      `;
      list.appendChild(row);
    });
  }

  function refreshTopCustomers() {
    const container = $('.kk-top-customers');
    if (!container) return;

    const data = window.__kkDashboard?.topCustomers;
    if (!data) return;

    const list = container.querySelector('[data-kk-customer-list]');
    if (!list) return;

    list.innerHTML = '';
    data.forEach((customer) => {
      const item = document.createElement('div');
      item.className = 'kk-top-customers__item';
      item.innerHTML = `
        <div class="kk-top-customers__name">${customer.name}</div>
        <div class="kk-top-customers__meta">${customer.invoices} invoice${customer.invoices === 1 ? '' : 's'}</div>
        <div class="kk-top-customers__value">${formatCurrency(customer.total)}</div>
      `;
      list.appendChild(item);
    });
  }

  function refreshWeeklySales() {
    const container = $('.kk-weekly-sales');
    if (!container) return;

    const data = window.__kkDashboard?.weeklySales;
    if (!data) return;

    const valueEl = container.querySelector('[data-kk-weekly-value]');
    const changeEl = container.querySelector('[data-kk-weekly-change]');
    const targetEl = container.querySelector('[data-kk-weekly-target]');

    if (valueEl) valueEl.textContent = formatCurrency(data.value, '$');
    if (changeEl) {
      const sign = data.change >= 0 ? '+' : '';
      changeEl.textContent = `${sign}${formatPercent(data.change)}`;
      changeEl.className =
        `kk-stat-card__change ${data.change >= 0 ? 'text-success' : 'text-danger'}`;
    }
    if (targetEl) targetEl.textContent = formatPercent(data.target);
  }

  function init() {
    $$('.kk-stat-card').forEach(refreshStatCard);
    refreshRevenueOverview();
    refreshInvoiceOverview();
    refreshWeeklySales();
    refreshPaymentDistribution();
    refreshActivityFeed();
    refreshTopCustomers();
  }

  return { init };
})();

if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    KanakkuDashboard.init();
  });
}

export {};
