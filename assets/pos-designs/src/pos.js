(() => {
  'use strict';

  // ---------------------------------------------------------------------------
  // 01 · Demo catalog and state: browser-persisted POS session model.
  // ---------------------------------------------------------------------------
  const STORAGE_KEY = 'structa-pos-demo-v2';
  const CATEGORIES = [
    { id: 'All Products', icon: '▦' }, { id: 'Beverages', icon: '☕' },
    { id: 'Snacks', icon: '🍔' }, { id: 'Meals', icon: '🍽️' },
    { id: 'Desserts', icon: '🍰' }, { id: 'Sides', icon: '🍟' },
    { id: 'Other', icon: '•••' }
  ];
  const DEFAULT_PRODUCTS = [
    {id:'p1', name:'Americano', category:'Beverages', price:45, sku:'BEV-001', barcode:'6221000000011', emoji:'☕', stock:42, popular:true, bestseller:true, favorite:true},
    {id:'p2', name:'Orange Juice', category:'Beverages', price:35, sku:'BEV-002', barcode:'6221000000028', emoji:'🥤', stock:28, popular:true, bestseller:true, isNew:true},
    {id:'p3', name:'Beef Burger', category:'Meals', price:120, sku:'MEAL-001', barcode:'6221000000035', emoji:'🍔', stock:18, popular:true, bestseller:true, salePrice:110, favorite:true},
    {id:'p4', name:'Chocolate Cake', category:'Desserts', price:80, sku:'DES-001', barcode:'6221000000042', emoji:'🍰', stock:12, popular:true, isNew:true, favorite:true},
    {id:'p5', name:'Water 1L', category:'Beverages', price:10, sku:'BEV-003', barcode:'6221000000059', emoji:'💧', stock:80, popular:true, bestseller:true},
    {id:'p6', name:'Cola', category:'Beverages', price:15, sku:'BEV-004', barcode:'6221000000066', emoji:'🥫', stock:3, popular:true, salePrice:12},
    {id:'p7', name:'French Fries', category:'Sides', price:30, sku:'SIDE-001', barcode:'6221000000073', emoji:'🍟', stock:25, popular:true, bestseller:true, favorite:true},
    {id:'p8', name:'Pizza Slice', category:'Meals', price:70, sku:'MEAL-002', barcode:'6221000000080', emoji:'🍕', stock:16, popular:true},
    {id:'p9', name:'Iced Latte', category:'Beverages', price:65, sku:'BEV-005', barcode:'6221000000097', emoji:'🧋', stock:20, isNew:true, bestseller:true},
    {id:'p10', name:'Chicken Wrap', category:'Meals', price:95, sku:'MEAL-003', barcode:'6221000000103', emoji:'🌯', stock:14, bestseller:true},
    {id:'p11', name:'Vanilla Muffin', category:'Desserts', price:38, sku:'DES-002', barcode:'6221000000110', emoji:'🧁', stock:0, isNew:true},
    {id:'p12', name:'Onion Rings', category:'Sides', price:32, sku:'SIDE-002', barcode:'6221000000127', emoji:'🧅', stock:9, salePrice:28},
    {id:'p13', name:'Greek Salad', category:'Meals', price:85, sku:'MEAL-004', barcode:'6221000000134', emoji:'🥗', stock:11, isNew:true},
    {id:'p14', name:'Mineral Water', category:'Beverages', price:8, sku:'BEV-006', barcode:'6221000000141', emoji:'🫗', stock:36},
    {id:'p15', name:'Brownie', category:'Desserts', price:42, sku:'DES-003', barcode:'6221000000158', emoji:'🍫', stock:7, salePrice:35, favorite:true},
    {id:'p16', name:'Cookie', category:'Other', price:22, sku:'OTH-001', barcode:'6221000000165', emoji:'🍪', stock:19, popular:true}
  ];

  const freshState = () => ({
    products: structuredClone(DEFAULT_PRODUCTS), cart: [], heldOrders: [], receipts: [],
    category: 'All Products', tab: 'Popular', query: '', showFavorites: false,
    inStockOnly: true, onSaleOnly: false, layout: 'grid', orderType: 'dine-in',
    discount: { type: 'fixed', value: 0 }, note: '', customer: '', table: 'T01',
    previewPinned: false,
    settings: { taxRate: 14, deliveryFee: 20, currency: 'EGP', storeName: 'Structa Café', cashier: 'Cashier' }
  });

  function loadState() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
      if (!saved) return freshState();
      const base = freshState();
      return {
        ...base, ...saved,
        // Visibility is a session preference: every fresh page load starts collapsed.
        previewPinned: false,
        products: Array.isArray(saved.products) && saved.products.length ? saved.products : base.products,
        cart: Array.isArray(saved.cart) ? saved.cart : [],
        heldOrders: Array.isArray(saved.heldOrders) ? saved.heldOrders : [],
        receipts: Array.isArray(saved.receipts) ? saved.receipts : [],
        settings: { ...base.settings, ...(saved.settings || {}) },
        discount: { ...base.discount, ...(saved.discount || {}) }
      };
    } catch (error) { console.warn('Could not load saved POS state:', error); return freshState(); }
  }

  let state = loadState();
  let currentReceipt = null;
  let paymentMethod = 'cash';
  let discountDraft = { type: state.discount.type, value: state.discount.value };

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  // Measure the sticky header so the pinned order pane always begins beneath it,
  // including when the header wraps on tablet and narrow desktop widths.
  const appHeader = $('#app > header');
  const syncHeaderHeight = () => {
    if (appHeader) document.documentElement.style.setProperty('--pos-header-height', `${Math.ceil(appHeader.getBoundingClientRect().height)}px`);
  };
  syncHeaderHeight();
  if (appHeader && 'ResizeObserver' in window) new ResizeObserver(syncHeaderHeight).observe(appHeader);
  else window.addEventListener('resize', syncHeaderHeight, { passive: true });

  const money = value => `${state.settings.currency} ${Number(value || 0).toFixed(2)}`;
  const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
  const productById = id => state.products.find(product => product.id === id);
  const effectivePrice = product => Number(product.salePrice ?? product.price);

  function persist() {
    try {
      // UI visibility is deliberately ephemeral; never persist an expanded/pinned order panel.
      const persistedState = { ...state, previewPinned: false };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(persistedState));
    } catch (error) { console.warn('Could not save POS state:', error); toast('Browser storage is unavailable. Changes may not persist.', 'warning'); }
  }

  // ---------------------------------------------------------------------------
  // 02 · Pricing engine: subtotal, discount, delivery fee, tax, total and quantity.
  // Production note: mirror this calculation on the server before accepting payment.
  // ---------------------------------------------------------------------------
  function totals() {
    const subtotal = state.cart.reduce((sum, row) => {
      const product = productById(row.productId);
      return sum + (product ? effectivePrice(product) * row.qty : 0);
    }, 0);
    const discount = state.discount.type === 'percent'
      ? subtotal * Math.min(100, Math.max(0, Number(state.discount.value) || 0)) / 100
      : Math.min(subtotal, Math.max(0, Number(state.discount.value) || 0));
    const delivery = state.orderType === 'delivery' ? Number(state.settings.deliveryFee) || 0 : 0;
    const taxable = Math.max(0, subtotal - discount + delivery);
    const tax = taxable * (Math.max(0, Number(state.settings.taxRate) || 0) / 100);
    const total = taxable + tax;
    const count = state.cart.reduce((sum, row) => sum + row.qty, 0);
    return { subtotal, discount, delivery, tax, total, count };
  }

  function toast(message, type = 'success') {
    const colors = type === 'error' ? 'border-rose-200 bg-rose-50 text-rose-800' : type === 'warning' ? 'border-amber-200 bg-amber-50 text-amber-900' : 'border-emerald-200 bg-emerald-50 text-emerald-900';
    const node = document.createElement('div');
    node.className = `toast-enter pointer-events-auto flex items-start gap-2 rounded-2xl border px-4 py-3 text-sm font-semibold shadow-xl ${colors}`;
    node.innerHTML = `<span class="mt-0.5">${type === 'error' ? '!' : type === 'warning' ? '⚠' : '✓'}</span><span class="flex-1">${esc(message)}</span><button class="ml-2 text-lg leading-none opacity-60" aria-label="Dismiss">×</button>`;
    $('#toastHost').append(node);
    $('button', node).addEventListener('click', () => node.remove());
    setTimeout(() => node.remove(), 3600);
  }

  // ---------------------------------------------------------------------------
  // 03 · Catalog rendering: category navigation, filtering and product cards.
  // ---------------------------------------------------------------------------
  function renderCategories() {
    const activeClass = 'bg-blue-600 text-white shadow-md shadow-blue-600/15';
    const inactiveClass = 'text-slate-600 hover:bg-slate-50';
    $('#desktopCategories').innerHTML = CATEGORIES.map(category => `
      <button data-category="${esc(category.id)}" class="category-btn flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-semibold transition ${state.category === category.id ? activeClass : inactiveClass}">
        <span class="grid h-8 w-8 shrink-0 place-items-center rounded-xl ${state.category === category.id ? 'bg-white/15' : 'bg-slate-100'}">${category.icon}</span><span class="truncate">${esc(category.id)}</span>
      </button>`).join('');
    $('#mobileCategories').innerHTML = CATEGORIES.map(category => `
      <button data-category="${esc(category.id)}" class="category-btn shrink-0 rounded-xl border px-3.5 py-2 text-xs font-bold transition ${state.category === category.id ? 'border-blue-600 bg-blue-600 text-white' : 'border-slate-200 bg-white text-slate-600'}">${category.icon} ${esc(category.id)}</button>`).join('');
    $('#categoryCount').textContent = `${CATEGORIES.length - 1} groups`;
  }

  function filteredProducts() {
    const query = state.query.trim().toLowerCase();
    return state.products.filter(product => {
      const searchable = [product.name, product.sku, product.barcode, product.category].join(' ').toLowerCase();
      if (query && !searchable.includes(query)) return false;
      if (state.category !== 'All Products' && product.category !== state.category) return false;
      if (state.showFavorites && !product.favorite) return false;
      if (state.inStockOnly && product.stock <= 0) return false;
      if (state.onSaleOnly && !product.salePrice) return false;
      if (state.tab === 'Popular' && !product.popular) return false;
      if (state.tab === 'Best Sellers' && !product.bestseller) return false;
      if (state.tab === 'New' && !product.isNew) return false;
      if (state.tab === 'Offers' && !product.salePrice) return false;
      return true;
    });
  }

  function renderProducts() {
    const products = filteredProducts();
    $('#productResultCount').textContent = `${products.length} product${products.length === 1 ? '' : 's'}`;
    $('#inventorySummary').textContent = `${state.products.filter(p => p.stock > 0).length} available • ${state.products.length} SKUs`;
    $('#productsGrid').className = state.layout === 'list'
      ? 'product-list grid grid-cols-1 gap-2'
      : 'grid grid-cols-2 gap-3 sm:grid-cols-3 2xl:grid-cols-4';
    $('#productsGrid').innerHTML = products.map(product => {
      const inCart = state.cart.find(row => row.productId === product.id)?.qty || 0;
      const soldOut = product.stock <= 0;
      return `<button data-add-product="${product.id}" class="card product-card group relative min-w-0 rounded-2xl border border-slate-200 bg-white p-2.5 text-left shadow-card hover:-translate-y-0.5 hover:border-blue-300 hover:shadow-soft ${soldOut ? 'cursor-not-allowed opacity-60' : ''}" ${soldOut ? 'disabled' : ''} aria-label="Add ${esc(product.name)} to order">
        <div class="product-image relative mb-2.5 grid h-28 place-items-center overflow-hidden rounded-xl bg-gradient-to-br from-slate-50 to-blue-50 text-6xl sm:h-32 sm:text-7xl">
          <span class="drop-shadow-sm transition-transform duration-200 group-hover:scale-110">${product.emoji}</span>
          ${product.salePrice ? '<span class="absolute left-2 top-2 rounded-lg bg-rose-500 px-2 py-1 text-[9px] font-black uppercase tracking-wide text-white">Offer</span>' : ''}
          ${soldOut ? '<span class="absolute inset-0 grid place-items-center bg-white/65 text-xs font-black uppercase tracking-wider text-rose-600">Out of stock</span>' : ''}
          <span class="product-actions absolute right-2 top-2 grid h-7 w-7 place-items-center rounded-full bg-white/90 text-sm text-amber-500 shadow-sm" data-favorite="${product.id}" role="button" aria-label="Toggle favorite">${product.favorite ? '★' : '☆'}</span>
          ${inCart ? `<span class="badge badge-primary absolute bottom-2 right-2 rounded-lg px-2 py-1 text-[10px] font-black text-white">${inCart} in order</span>` : ''}
        </div>
        <div class="min-w-0"><div class="truncate text-sm font-extrabold text-slate-800">${esc(product.name)}</div><div class="mt-0.5 truncate text-[10px] font-semibold uppercase tracking-wide text-slate-400">${esc(product.sku)} · ${esc(product.category)}</div>
          <div class="product-meta mt-2"><div class="flex items-baseline gap-1.5"><span class="text-base font-black text-blue-700">${money(effectivePrice(product))}</span>${product.salePrice ? `<span class="text-[11px] font-semibold text-slate-400 line-through">${money(product.price)}</span>` : ''}</div><span class="text-[10px] font-semibold ${product.stock <= 5 ? 'text-amber-600' : 'text-slate-400'}">${product.stock} left</span></div>
        </div>
      </button>`;
    }).join('');
    $('#emptyProducts').classList.toggle('hidden', products.length > 0);
    $('#productsGrid').classList.toggle('hidden', products.length === 0);
    $$('#productTabs button').forEach(button => {
      const active = button.dataset.tab === state.tab;
      button.className = `product-tab shrink-0 rounded-xl px-4 py-2.5 text-xs font-bold ${active ? 'bg-blue-600 text-white shadow-sm' : 'border border-slate-200 bg-white text-slate-600 hover:border-blue-200'}`;
    });
    $('#favoritesBtn').classList.toggle('border-amber-300', state.showFavorites);
    $('#favoritesBtn').classList.toggle('bg-amber-50', state.showFavorites);
    $('#favoritesBtn').setAttribute('aria-pressed', String(state.showFavorites));
  }

  // ---------------------------------------------------------------------------
  // 04 · Cart components: full cart markup, live preview, and responsive drawer.
  // ---------------------------------------------------------------------------
  function cartPanelMarkup() {
    const t = totals();
    const empty = state.cart.length === 0;
    const orderTypeName = ({'dine-in':'Dine-in','takeaway':'Takeaway','delivery':'Delivery'})[state.orderType];
    const rows = state.cart.map(row => {
      const product = productById(row.productId);
      if (!product) return '';
      const line = effectivePrice(product) * row.qty;
      return `<div class="order-line-enter flex gap-3 border-b border-slate-100 px-4 py-3 last:border-0">
        <div class="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-slate-50 text-3xl">${product.emoji}</div>
        <div class="min-w-0 flex-1"><div class="flex items-start justify-between gap-2"><div class="min-w-0"><div class="truncate text-sm font-extrabold text-slate-800">${esc(product.name)}</div><div class="mt-0.5 text-[10px] font-semibold text-emerald-600">● In stock · ${money(effectivePrice(product))}</div></div><button data-cart-action="remove" data-product-id="${product.id}" title="Remove item" data-tip="Remove item" class="grid h-7 w-7 shrink-0 place-items-center rounded-lg text-lg text-slate-300 hover:bg-rose-50 hover:text-rose-500" aria-label="Remove ${esc(product.name)}">×</button></div>
          <div class="mt-2 flex items-center justify-between gap-2"><div class="flex items-center rounded-lg border border-slate-200 bg-white"><button data-cart-action="decrease" data-product-id="${product.id}" title="Decrease quantity" class="grid h-7 w-7 place-items-center text-slate-500 hover:bg-slate-50" aria-label="Decrease quantity">−</button><span class="min-w-7 text-center text-xs font-black">${row.qty}</span><button data-cart-action="increase" data-product-id="${product.id}" title="Increase quantity" class="grid h-7 w-7 place-items-center text-slate-500 hover:bg-slate-50" aria-label="Increase quantity">＋</button></div><span class="text-sm font-black text-slate-800">${money(line)}</span></div>
        </div>
      </div>`;
    }).join('');
    return `<section class="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-card">
      <div class="flex items-center justify-between bg-blue-600 px-4 py-4 text-white"><div><div class="flex items-center gap-2 text-sm font-extrabold"><svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 4h2l2.2 11.2a2 2 0 0 0 2 1.6h7.9a2 2 0 0 0 2-1.6L21 8H6"/><circle cx="10" cy="20" r="1"/><circle cx="18" cy="20" r="1"/></svg>Current order <span class="rounded-full bg-white/15 px-2 py-0.5 text-[10px]">${t.count}</span></div><div class="mt-1 text-[10px] font-semibold text-blue-100">${orderTypeName}${state.orderType === 'dine-in' ? ` · Table ${esc(state.table)}` : ''}</div></div><button data-cart-action="clear" title="Remove all items from this order" class="rounded-lg px-2 py-1 text-[11px] font-bold text-blue-100 hover:bg-white/10 hover:text-white" ${empty ? 'disabled' : ''}>Clear all</button></div>
      ${empty ? `<div class="px-5 py-10 text-center"><div class="mx-auto grid h-16 w-16 place-items-center rounded-2xl bg-slate-100 text-3xl">🛒</div><h3 class="mt-4 text-sm font-extrabold text-slate-800">Your order is empty</h3><p class="mt-1 text-xs leading-5 text-slate-500">Choose a product from the catalog to start a sale.</p></div>` : `<div class="max-h-[390px] overflow-y-auto scrollbar-thin">${rows}</div>`}
      <div class="border-t border-slate-100 bg-slate-50/70 p-4">
        <div class="mb-3 grid grid-cols-2 gap-2"><button data-cart-action="customer" title="Add or edit customer details" class="flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-2 py-2 text-[11px] font-bold text-slate-600 hover:border-blue-200"><span>♙</span>${state.customer ? esc(state.customer) : 'Customer'}</button><button data-cart-action="notes" title="Add or edit order notes" class="flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-2 py-2 text-[11px] font-bold text-slate-600 hover:border-blue-200"><span>▤</span>${state.note ? 'Edit note' : 'Add note'}</button></div>
        <div class="space-y-2 text-xs"><div class="flex justify-between text-slate-500"><span>Subtotal</span><span class="font-semibold text-slate-700">${money(t.subtotal)}</span></div><div class="flex justify-between text-slate-500"><span class="flex items-center gap-1">Discount ${t.discount > 0 ? `<span class="rounded bg-emerald-50 px-1.5 py-0.5 text-[9px] font-bold text-emerald-700">${state.discount.type === 'percent' ? `${state.discount.value}%` : 'Applied'}</span>` : ''}</span><span class="font-semibold text-emerald-700">− ${money(t.discount)}</span></div><div class="flex justify-between text-slate-500"><span>Tax (${Number(state.settings.taxRate)}%)</span><span class="font-semibold text-slate-700">${money(t.tax)}</span></div>${t.delivery ? `<div class="flex justify-between text-slate-500"><span>Delivery fee</span><span class="font-semibold text-slate-700">${money(t.delivery)}</span></div>` : ''}</div>
        <div class="mt-3 flex items-center justify-between rounded-2xl bg-blue-50 px-3.5 py-3"><span class="text-sm font-extrabold text-blue-800">Total due</span><span class="text-xl font-black tracking-tight text-blue-800">${money(t.total)}</span></div>
        <div class="mt-3 grid grid-cols-2 gap-2"><button data-cart-action="discount" title="Apply a fixed or percentage discount" class="btn btn-outline btn-sm rounded-xl border-slate-200 bg-white px-3 py-2.5 text-xs font-bold text-slate-600 hover:border-blue-200">％ Discount</button><button data-cart-action="hold" title="Save this order for later" class="btn btn-outline btn-sm rounded-xl border-slate-200 bg-white px-3 py-2.5 text-xs font-bold text-slate-600 hover:border-blue-200">Ⅱ Hold order</button></div>
        <button data-cart-action="checkout" title="Review payment and complete this sale" class="btn btn-success mt-3 flex w-full items-center justify-between rounded-2xl border-0 px-4 py-3.5 text-white shadow-lg shadow-emerald-600/15 transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:shadow-none" ${empty ? 'disabled' : ''}><span class="flex items-center gap-2 text-sm font-extrabold"><svg class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h3"/></svg>Proceed to payment</span><span class="text-sm font-black">${money(t.total)}　→</span></button>
        <p class="mt-2 text-center text-[10px] font-medium text-slate-400">Review the order before completing payment.</p>
      </div>
    </section>`;
  }

  /**
   * Build a compact, live order preview from the same state used by the primary cart.
   * This view is intentionally read-through: quantity controls reuse the existing cart actions.
   * @returns {string} Safe HTML for the preview panel.
   */
  function orderPreviewMarkup() {
    const t = totals();
    const empty = state.cart.length === 0;
    const orderLabel = ({'dine-in':'Dine-in','takeaway':'Takeaway','delivery':'Delivery'})[state.orderType];
    const items = state.cart.map(row => {
      const product = productById(row.productId);
      if (!product) return '';
      return `<article class="flex items-center gap-3 border-b border-slate-100 px-4 py-3 last:border-0">
        <span class="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-slate-50 text-2xl">${product.emoji}</span>
        <span class="min-w-0 flex-1"><span class="block truncate text-xs font-extrabold text-slate-800">${esc(product.name)}</span><span class="mt-0.5 block text-[10px] text-slate-500">${row.qty} × ${money(effectivePrice(product))}</span></span>
        <span class="flex shrink-0 items-center gap-1 rounded-lg border border-slate-200 bg-white p-0.5"><button data-cart-action="decrease" data-product-id="${product.id}" class="grid h-6 w-6 place-items-center rounded-md text-slate-500 hover:bg-slate-100" aria-label="Decrease ${esc(product.name)}">−</button><strong class="min-w-5 text-center text-[11px]">${row.qty}</strong><button data-cart-action="increase" data-product-id="${product.id}" class="grid h-6 w-6 place-items-center rounded-md text-slate-500 hover:bg-slate-100" aria-label="Increase ${esc(product.name)}">+</button></span>
        <strong class="w-[76px] text-right text-xs font-extrabold text-slate-800">${money(effectivePrice(product) * row.qty)}</strong>
      </article>`;
    }).join('');
    const orderDetails = [
      `<span class="rounded-lg bg-blue-50 px-2 py-1 text-[10px] font-bold text-blue-700">${orderLabel}</span>`,
      state.orderType === 'dine-in' ? `<span class="rounded-lg bg-slate-100 px-2 py-1 text-[10px] font-semibold text-slate-600">Table ${esc(state.table)}</span>` : '',
      state.customer ? `<span class="rounded-lg bg-slate-100 px-2 py-1 text-[10px] font-semibold text-slate-600">${esc(state.customer)}</span>` : ''
    ].filter(Boolean).join('');
    return `<div class="flex min-h-0 flex-1 flex-col">
      <div class="flex flex-wrap items-center gap-1.5 border-b border-slate-100 px-4 py-2.5">${orderDetails}</div>
      ${state.note ? `<div class="border-b border-slate-100 bg-amber-50/60 px-4 py-2"><p class="line-clamp-2 text-[10px] leading-4 text-amber-900"><strong>Order note:</strong> ${esc(state.note)}</p></div>` : ''}
      ${empty ? `<div class="grid flex-1 place-items-center px-6 py-9 text-center"><div><div class="mx-auto grid h-12 w-12 place-items-center rounded-2xl bg-slate-100 text-2xl">🛒</div><p class="mt-3 text-sm font-extrabold text-slate-800">Nothing in this order yet</p><p class="mt-1 text-xs leading-5 text-slate-500">Add a product and this preview will update automatically.</p></div></div>` : `<div class="preview-items">${items}</div>`}
      <div class="border-t border-slate-100 bg-slate-50/90 px-4 py-3">
        <div class="space-y-1.5 text-[11px]"><div class="flex justify-between text-slate-500"><span>Subtotal</span><strong class="text-slate-700">${money(t.subtotal)}</strong></div><div class="flex justify-between text-slate-500"><span>Discount</span><strong class="text-emerald-700">− ${money(t.discount)}</strong></div><div class="flex justify-between text-slate-500"><span>Tax (${Number(state.settings.taxRate)}%)</span><strong class="text-slate-700">${money(t.tax)}</strong></div>${t.delivery ? `<div class="flex justify-between text-slate-500"><span>Delivery</span><strong class="text-slate-700">${money(t.delivery)}</strong></div>` : ''}</div>
        <div class="mt-2.5 flex items-center justify-between rounded-xl bg-blue-50 px-3 py-2.5"><span class="text-xs font-extrabold text-blue-800">Total due</span><strong class="text-lg font-black text-blue-800">${money(t.total)}</strong></div>
        <div class="mt-3 grid grid-cols-[1fr_1fr_1.3fr] gap-2"><button data-preview-action="hold" class="btn btn-outline btn-sm rounded-xl border-slate-200 bg-white px-2 py-2.5 text-[10px] font-extrabold text-slate-600 transition hover:border-blue-200 hover:text-blue-700" ${empty ? 'disabled' : ''}>Hold</button><button data-preview-action="open-cart" class="btn btn-outline btn-sm rounded-xl border-slate-200 bg-white px-2 py-2.5 text-[10px] font-extrabold text-slate-600 transition hover:border-blue-200 hover:text-blue-700">Details</button><button data-preview-action="checkout" class="btn btn-success btn-sm rounded-xl px-2 py-2.5 text-[10px] font-extrabold text-white transition disabled:cursor-not-allowed disabled:bg-slate-300" ${empty ? 'disabled' : ''}>Checkout →</button></div>
      </div>
    </div>`;
  }

  /** Synchronize preview content, count badge, and current-session pin affordance. */
  function renderOrderPreview() {
    const content = $('#orderPreviewContent');
    if (!content) return;
    const t = totals();
    content.innerHTML = orderPreviewMarkup();
    $('#orderPreviewCount').textContent = t.count > 99 ? '99+' : String(t.count);
    $('#previewSubtitle').textContent = `${t.count} item${t.count === 1 ? '' : 's'} · live order summary`;
    $('#orderPreviewBtn').setAttribute('aria-label', `Show order preview, ${t.count} items, ${money(t.total)}`);
    $('#previewPinnedBadge').classList.toggle('hidden', !state.previewPinned);
    $('#previewPinBtn').setAttribute('aria-pressed', String(state.previewPinned));
    $('#previewPinBtn').textContent = state.previewPinned ? '📌' : '⌖';
    $('#previewPinBtn').setAttribute('aria-label', state.previewPinned ? 'Unpin order preview and return to floating mode' : 'Pin order preview as a right-side panel');
    const dockPin = $('#orderPreviewDockPin');
    if (dockPin) {
      dockPin.setAttribute('aria-pressed', String(state.previewPinned));
      dockPin.setAttribute('aria-label', state.previewPinned ? 'Unpin and collapse current order' : 'Pin and show current order');
      dockPin.classList.toggle('btn-primary', state.previewPinned);
      dockPin.classList.toggle('btn-outline', !state.previewPinned);
      dockPin.classList.toggle('text-white', state.previewPinned);
      dockPin.classList.toggle('text-slate-600', !state.previewPinned);
      dockPin.title = state.previewPinned ? 'Unpin current order' : 'Pin current order open';
    }
    $('#orderPreviewWidget').dataset.pinned = String(state.previewPinned);
    // Pinning changes the page layout as well as the panel state. On desktop,
    // the catalog yields a dedicated right column so products remain visible.
    document.body.classList.toggle('order-preview-docked', state.previewPinned);
    if (state.previewPinned) setOrderPreviewVisible(true);
  }

  /** Show or hide the floating panel without changing the user's pin preference. */
  function setOrderPreviewVisible(visible) {
    const panel = $('#orderPreviewPanel');
    if (!panel) return;
    panel.classList.toggle('is-visible', Boolean(visible));
    panel.setAttribute('aria-hidden', String(!visible));
    $('#orderPreviewBtn').setAttribute('aria-expanded', String(Boolean(visible)));
  }

  /** Pin or unpin the preview for the current page session. Every reload starts collapsed. */
  function setOrderPreviewPinned(pinned) {
    state.previewPinned = Boolean(pinned);
    persist();
    renderOrderPreview();
    setOrderPreviewVisible(state.previewPinned);
    toast(state.previewPinned ? 'Order preview pinned. It will stay visible.' : 'Order preview unpinned. It will hide when you move away.', 'success');
  }

  let previewCloseTimer = null;
  function scheduleOrderPreviewHide() {
    window.clearTimeout(previewCloseTimer);
    if (state.previewPinned) return;
    previewCloseTimer = window.setTimeout(() => {
      const widget = $('#orderPreviewWidget');
      const focusedInside = widget && widget.contains(document.activeElement);
      if (!focusedInside && !widget?.matches(':hover')) setOrderPreviewVisible(false);
    }, 240);
  }

  /** Open the full cart drawer from the floating preview for detail editing on any screen size. */
  function openCartDrawer() {
    $('#cartDrawer').classList.remove('hidden');
    $('#cartDrawer').classList.add('flex');
    if (state.previewPinned) {
      state.previewPinned = false;
      persist();
      renderOrderPreview();
    }
    setOrderPreviewVisible(false);
  }

  function renderCart() {
    const html = cartPanelMarkup();
    $('#cartDrawerContent').innerHTML = html;
    renderOrderPreview();
    const t = totals();
    $('#heldCount').textContent = state.heldOrders.length;
    $('#heldCount').classList.toggle('hidden', state.heldOrders.length === 0);
    $('#shiftSales').textContent = money(state.receipts.reduce((sum, receipt) => sum + receipt.total, 0));
  }

  function render() {
    renderCategories(); renderProducts(); renderCart();
    $('#inStockFilter').checked = state.inStockOnly;
    $('#onSaleFilter').checked = state.onSaleOnly;
    $('#inStockFilterMobile').checked = state.inStockOnly;
    $('#onSaleFilterMobile').checked = state.onSaleOnly;
    $$('#orderTypeButtons [data-order-type]').forEach(button => {
      const active = button.dataset.orderType === state.orderType;
      button.className = `order-type-btn rounded-xl px-3 py-2 text-xs font-bold ${active ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-500 hover:bg-white'}`;
    });
    $('#mobileOrderType').value = state.orderType;
    $('#todayLabel').textContent = new Intl.DateTimeFormat('en', { weekday: 'short', month: 'short', day: 'numeric' }).format(new Date());
  }

  // ---------------------------------------------------------------------------
  // 05 · Order operations: add/change/clear/hold/restore cart rows.
  // ---------------------------------------------------------------------------
  function addToCart(productId) {
    const product = productById(productId);
    if (!product) return;
    const row = state.cart.find(item => item.productId === productId);
    const currentQty = row?.qty || 0;
    if (currentQty >= product.stock) { toast(`Only ${product.stock} ${product.name} available.`, 'warning'); return; }
    if (row) row.qty += 1; else state.cart.push({ productId, qty: 1 });
    persist(); renderProducts(); renderCart();
    toast(`${product.name} added to order.`);
  }

  function changeQty(productId, delta) {
    const row = state.cart.find(item => item.productId === productId);
    const product = productById(productId);
    if (!row || !product) return;
    const next = row.qty + delta;
    if (next <= 0) state.cart = state.cart.filter(item => item.productId !== productId);
    else if (next > product.stock) toast(`Only ${product.stock} ${product.name} available.`, 'warning');
    else row.qty = next;
    persist(); renderProducts(); renderCart();
  }

  function clearCart(quiet = false) {
    state.cart = []; state.discount = {type:'fixed', value:0}; state.note = ''; state.customer = '';
    persist(); renderProducts(); renderCart();
    if (!quiet) toast('Current order cleared.');
  }

  function holdOrder() {
    if (!state.cart.length) { toast('Add products before holding an order.', 'warning'); return; }
    const order = {
      id: `H-${Date.now().toString().slice(-7)}`, createdAt: new Date().toISOString(),
      cart: structuredClone(state.cart), discount: structuredClone(state.discount),
      note: state.note, customer: state.customer, orderType: state.orderType, table: state.table,
      total: totals().total
    };
    state.heldOrders.unshift(order); clearCart(true); persist(); render();
    toast(`Order ${order.id} saved to held orders.`);
  }

  // ---------------------------------------------------------------------------
  // 06 · Dialog components: held orders, discounts, customer details, settings.
  // ---------------------------------------------------------------------------
  function openModal(content, options = {}) {
    const maxWidthClass = options.maxWidth === 'lg' ? 'max-w-lg' : options.maxWidth === 'sm' ? 'max-w-sm' : 'max-w-md';
    $('#modalHost').innerHTML = `<div class="modal-backdrop fixed inset-0 z-50 flex items-center justify-center overflow-y-auto p-3 sm:p-5" data-modal-backdrop><section class="my-auto w-full ${maxWidthClass} rounded-3xl border border-white/50 bg-white shadow-2xl" role="dialog" aria-modal="true" aria-label="${esc(options.label || 'POS dialog')}">${content}</section></div>`;
    $('#modalHost [data-modal-backdrop]').addEventListener('mousedown', event => { if (event.target === event.currentTarget) closeModal(); });
    const focusTarget = $('#modalHost input:not([type=hidden]), #modalHost button, #modalHost select');
    if (focusTarget) setTimeout(() => focusTarget.focus(), 30);
  }
  function closeModal() { $('#modalHost').innerHTML = ''; }
  function closeCartDrawer() {
    const drawer = $('#cartDrawer');
    drawer.classList.add('hidden');
    drawer.classList.remove('flex');
  }

  function openHeldOrders() {
    const orders = state.heldOrders;
    const body = orders.length ? orders.map(order => `<article class="rounded-2xl border border-slate-200 p-3"><div class="flex items-start justify-between gap-3"><div><div class="font-extrabold text-slate-800">${esc(order.id)} <span class="ml-1 rounded-md bg-amber-50 px-2 py-0.5 text-[9px] font-bold uppercase text-amber-700">Held</span></div><div class="mt-1 text-xs text-slate-500">${new Date(order.createdAt).toLocaleString()} · ${esc(order.customer || 'Walk-in customer')}</div><div class="mt-1 text-xs text-slate-500">${order.cart.reduce((sum,row)=>sum+row.qty,0)} items · ${esc(order.orderType)}</div></div><div class="text-right"><div class="font-black text-slate-900">${money(order.total)}</div><button data-held-delete="${order.id}" class="mt-2 text-xs font-bold text-rose-500 hover:text-rose-700">Delete</button></div></div><button data-held-restore="${order.id}" class="mt-3 w-full rounded-xl bg-blue-600 px-3 py-2.5 text-xs font-extrabold text-white hover:bg-blue-700">Restore order</button></article>`).join('') : `<div class="rounded-2xl border border-dashed border-slate-300 px-4 py-10 text-center"><div class="text-3xl">◷</div><p class="mt-2 text-sm font-bold text-slate-700">No held orders</p><p class="mt-1 text-xs text-slate-500">Use “Hold order” to save a sale and return to it later.</p></div>`;
    openModal(`<div class="flex items-center justify-between border-b border-slate-100 px-5 py-4"><div><h2 class="font-extrabold text-slate-900">Held orders</h2><p class="text-xs text-slate-500">${orders.length} saved order${orders.length===1?'':'s'}</p></div><button data-modal-close class="grid h-9 w-9 place-items-center rounded-xl bg-slate-100 text-xl text-slate-500">×</button></div><div class="max-h-[65vh] space-y-3 overflow-y-auto p-4">${body}</div>`, {label:'Held orders'});
  }

  function restoreHeldOrder(id) {
    if (state.cart.length && !confirm('Replace the current cart with this held order? Hold the current cart first if you need it.')) return;
    const index = state.heldOrders.findIndex(order => order.id === id);
    if (index < 0) return;
    const order = state.heldOrders[index];
    state.cart = structuredClone(order.cart); state.discount = structuredClone(order.discount);
    state.note = order.note || ''; state.customer = order.customer || ''; state.orderType = order.orderType || 'dine-in'; state.table = order.table || 'T01';
    state.heldOrders.splice(index, 1); persist(); closeModal(); render();
    toast(`Order ${id} restored.`);
  }

  function openDiscountModal() {
    discountDraft = {type: state.discount.type, value: state.discount.value};
    openModal(`<div class="border-b border-slate-100 px-5 py-4"><div class="flex items-center justify-between"><div><h2 class="font-extrabold text-slate-900">Apply order discount</h2><p class="text-xs text-slate-500">Discount is applied before tax.</p></div><button data-modal-close class="grid h-9 w-9 place-items-center rounded-xl bg-slate-100 text-xl text-slate-500">×</button></div></div><form id="discountForm" class="space-y-4 p-5"><div class="grid grid-cols-2 gap-2"><label class="cursor-pointer"><input type="radio" name="discountType" value="fixed" ${discountDraft.type==='fixed'?'checked':''} class="peer sr-only"><span class="block rounded-xl border border-slate-200 px-3 py-3 text-center text-sm font-bold text-slate-600 peer-checked:border-blue-500 peer-checked:bg-blue-50 peer-checked:text-blue-700">Fixed amount</span></label><label class="cursor-pointer"><input type="radio" name="discountType" value="percent" ${discountDraft.type==='percent'?'checked':''} class="peer sr-only"><span class="block rounded-xl border border-slate-200 px-3 py-3 text-center text-sm font-bold text-slate-600 peer-checked:border-blue-500 peer-checked:bg-blue-50 peer-checked:text-blue-700">Percentage</span></label></div><label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Discount value</span><input id="discountValue" type="number" min="0" step="0.01" value="${esc(discountDraft.value)}" class="w-full rounded-xl border border-slate-200 px-3 py-3 text-lg font-bold outline-none focus:border-blue-400" placeholder="0.00"></label><div class="rounded-xl bg-slate-50 p-3 text-xs text-slate-500">Current subtotal: <strong class="text-slate-800">${money(totals().subtotal)}</strong></div><div class="flex gap-2"><button type="button" data-modal-close class="flex-1 rounded-xl border border-slate-200 px-4 py-3 text-sm font-bold text-slate-600">Cancel</button><button class="flex-1 rounded-xl bg-blue-600 px-4 py-3 text-sm font-extrabold text-white">Apply discount</button></div><button type="button" id="removeDiscountBtn" class="w-full text-xs font-bold text-rose-500">Remove discount</button></form>`, {label:'Apply discount'});
    $('#discountForm').addEventListener('submit', event => {
      event.preventDefault();
      const type = $('input[name="discountType"]:checked').value;
      const value = Math.max(0, Number($('#discountValue').value) || 0);
      if (type === 'percent' && value > 100) { toast('Percentage cannot exceed 100%.', 'error'); return; }
      state.discount = {type, value}; persist(); closeModal(); renderCart(); toast('Discount updated.');
    });
    $('#removeDiscountBtn').addEventListener('click', () => { state.discount = {type:'fixed',value:0}; persist(); closeModal(); renderCart(); toast('Discount removed.'); });
  }

  function openDetailsModal(mode = 'notes') {
    const isCustomer = mode === 'customer';
    const title = isCustomer ? 'Customer details' : 'Order notes';
    openModal(`<div class="flex items-center justify-between border-b border-slate-100 px-5 py-4"><div><h2 class="font-extrabold text-slate-900">${title}</h2><p class="text-xs text-slate-500">Optional information for this order.</p></div><button data-modal-close class="grid h-9 w-9 place-items-center rounded-xl bg-slate-100 text-xl text-slate-500">×</button></div><form id="detailsForm" class="space-y-4 p-5">${isCustomer ? `<label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Customer name</span><input id="customerInput" value="${esc(state.customer)}" maxlength="80" class="w-full rounded-xl border border-slate-200 px-3 py-3 text-sm outline-none focus:border-blue-400" placeholder="Walk-in customer"></label>` : `<label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Order note</span><textarea id="noteInput" rows="4" maxlength="500" class="w-full resize-none rounded-xl border border-slate-200 px-3 py-3 text-sm outline-none focus:border-blue-400" placeholder="e.g. No onions, extra sauce…">${esc(state.note)}</textarea></label>`}${state.orderType === 'dine-in' ? `<label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Table number</span><input id="tableInput" value="${esc(state.table)}" maxlength="12" class="w-full rounded-xl border border-slate-200 px-3 py-3 text-sm outline-none focus:border-blue-400"></label>` : ''}<div class="flex gap-2"><button type="button" data-modal-close class="flex-1 rounded-xl border border-slate-200 px-4 py-3 text-sm font-bold text-slate-600">Cancel</button><button class="flex-1 rounded-xl bg-blue-600 px-4 py-3 text-sm font-extrabold text-white">Save details</button></div></form>`, {label:title});
    $('#detailsForm').addEventListener('submit', event => { event.preventDefault(); if (isCustomer) state.customer = $('#customerInput').value.trim(); else state.note = $('#noteInput').value.trim(); if ($('#tableInput')) state.table = $('#tableInput').value.trim() || 'T01'; persist(); closeModal(); renderCart(); toast('Order details saved.'); });
  }

  function openSettingsModal() {
    openModal(`<div class="flex items-center justify-between border-b border-slate-100 px-5 py-4"><div><h2 class="font-extrabold text-slate-900">Register settings</h2><p class="text-xs text-slate-500">Local demo configuration</p></div><button data-modal-close class="grid h-9 w-9 place-items-center rounded-xl bg-slate-100 text-xl text-slate-500">×</button></div><form id="settingsForm" class="space-y-4 p-5"><label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Store name</span><input id="storeNameSetting" value="${esc(state.settings.storeName)}" class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm"></label><div class="grid grid-cols-2 gap-3"><label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Tax rate (%)</span><input id="taxSetting" type="number" min="0" max="100" step="0.01" value="${state.settings.taxRate}" class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm"></label><label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Delivery fee</span><input id="deliverySetting" type="number" min="0" step="0.01" value="${state.settings.deliveryFee}" class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm"></label></div><label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Currency label</span><input id="currencySetting" maxlength="6" value="${esc(state.settings.currency)}" class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm"></label><div class="rounded-xl bg-amber-50 p-3 text-xs leading-5 text-amber-800">These settings are stored in this browser for demonstration. Connect them to your business configuration API before production use.</div><div class="flex gap-2"><button type="button" data-modal-close class="flex-1 rounded-xl border border-slate-200 px-4 py-3 text-sm font-bold text-slate-600">Cancel</button><button class="flex-1 rounded-xl bg-blue-600 px-4 py-3 text-sm font-extrabold text-white">Save settings</button></div><button type="button" id="resetDemoBtn" class="w-full text-xs font-bold text-rose-500">Reset demo data</button></form>`, {label:'Register settings'});
    $('#settingsForm').addEventListener('submit', event => {
      event.preventDefault();
      const tax = Number($('#taxSetting').value), fee = Number($('#deliverySetting').value);
      if (!Number.isFinite(tax) || tax < 0 || tax > 100 || !Number.isFinite(fee) || fee < 0) { toast('Enter valid tax and delivery values.', 'error'); return; }
      state.settings.taxRate = tax; state.settings.deliveryFee = fee; state.settings.storeName = $('#storeNameSetting').value.trim() || 'My Store'; state.settings.currency = $('#currencySetting').value.trim() || 'EGP';
      persist(); closeModal(); renderCart(); toast('Register settings saved.');
    });
    $('#resetDemoBtn').addEventListener('click', () => { if (!confirm('Reset products, held orders, receipts and settings to the original demo data?')) return; state = freshState(); persist(); closeModal(); render(); toast('Demo data reset.'); });
  }

  // ---------------------------------------------------------------------------
  // 07 · Checkout and receipt components: simulated payment and print layout.
  // ---------------------------------------------------------------------------
  function openPaymentModal() {
    if (!state.cart.length) { toast('Add at least one product before checkout.', 'warning'); return; }
    paymentMethod = 'cash';
    const t = totals();
    const methods = [ ['cash','Cash','💵'], ['card','Card','💳'], ['wallet','Wallet','📱'] ];
    openModal(`<div class="flex items-center justify-between border-b border-slate-100 px-5 py-4"><div><h2 class="font-extrabold text-slate-900">Complete payment</h2><p class="text-xs text-slate-500">Confirm the amount and payment method.</p></div><button data-modal-close class="grid h-9 w-9 place-items-center rounded-xl bg-slate-100 text-xl text-slate-500">×</button></div><form id="paymentForm" class="space-y-4 p-5"><div class="rounded-2xl bg-slate-900 p-4 text-white"><div class="text-xs font-semibold text-slate-300">Amount due</div><div class="mt-1 text-3xl font-black tracking-tight">${money(t.total)}</div><div class="mt-2 text-xs text-slate-300">${t.count} item${t.count===1?'':'s'} · ${esc(state.orderType)}${state.customer ? ` · ${esc(state.customer)}` : ''}</div></div><div><div class="mb-2 text-xs font-bold text-slate-600">Payment method</div><div class="grid grid-cols-3 gap-2">${methods.map(([id,label,icon]) => `<label class="cursor-pointer"><input type="radio" name="paymentMethod" value="${id}" ${id==='cash'?'checked':''} class="peer sr-only"><span class="flex flex-col items-center gap-1 rounded-xl border border-slate-200 px-2 py-3 text-xs font-bold text-slate-600 peer-checked:border-blue-500 peer-checked:bg-blue-50 peer-checked:text-blue-700"><span class="text-xl">${icon}</span>${label}</span></label>`).join('')}</div></div><div id="cashReceivedWrap"><label class="block"><span class="mb-1.5 block text-xs font-bold text-slate-600">Cash received</span><input id="cashReceived" type="number" min="0" step="0.01" value="${t.total.toFixed(2)}" class="w-full rounded-xl border border-slate-200 px-3 py-3 text-lg font-bold outline-none focus:border-blue-400"></label><div class="mt-2 flex items-center justify-between rounded-xl bg-emerald-50 px-3 py-2 text-xs"><span class="font-semibold text-emerald-700">Change due</span><strong id="changeDue" class="text-sm text-emerald-800">${money(0)}</strong></div><div class="mt-2 flex gap-2"><button type="button" data-cash-shortcut="exact" class="flex-1 rounded-lg border border-slate-200 px-2 py-2 text-[11px] font-bold text-slate-600">Exact amount</button><button type="button" data-cash-shortcut="round" class="flex-1 rounded-lg border border-slate-200 px-2 py-2 text-[11px] font-bold text-slate-600">Round up</button></div></div><div class="rounded-xl border border-amber-200 bg-amber-50 p-3 text-[11px] leading-5 text-amber-800">Demo mode: this records a local transaction only. It does not charge a real card or wallet.</div><div class="flex gap-2"><button type="button" data-modal-close class="flex-1 rounded-xl border border-slate-200 px-4 py-3 text-sm font-bold text-slate-600">Back</button><button class="flex-1 rounded-xl bg-emerald-600 px-4 py-3 text-sm font-extrabold text-white hover:bg-emerald-700">Confirm payment</button></div></form>`, {label:'Complete payment'});

    const updateCash = () => {
      const due = totals().total;
      const received = Math.max(0, Number($('#cashReceived')?.value) || 0);
      $('#changeDue').textContent = money(Math.max(0, received - due));
    };
    $('#paymentForm').addEventListener('change', event => {
      if (event.target.name === 'paymentMethod') {
        paymentMethod = event.target.value;
        $('#cashReceivedWrap').classList.toggle('hidden', paymentMethod !== 'cash');
      }
    });
    $('#cashReceived').addEventListener('input', updateCash);
    $$('[data-cash-shortcut]').forEach(button => button.addEventListener('click', () => {
      const due = totals().total;
      $('#cashReceived').value = button.dataset.cashShortcut === 'exact' ? due.toFixed(2) : (Math.ceil(due / 50) * 50).toFixed(2);
      updateCash();
    }));
    $('#paymentForm').addEventListener('submit', event => {
      event.preventDefault();
      const received = paymentMethod === 'cash' ? Number($('#cashReceived').value) : t.total;
      if (paymentMethod === 'cash' && received < t.total) { toast('Cash received is less than the amount due.', 'error'); return; }
      completePayment(paymentMethod, received);
    });
    updateCash();
  }

  function completePayment(method, received) {
    const t = totals();
    const receipt = {
      id: `POS-${Date.now().toString().slice(-8)}`, createdAt: new Date().toISOString(),
      items: state.cart.map(row => { const product = productById(row.productId); return {name:product.name, sku:product.sku, emoji:product.emoji, qty:row.qty, price:effectivePrice(product), total:effectivePrice(product)*row.qty}; }),
      subtotal:t.subtotal, discount:t.discount, tax:t.tax, delivery:t.delivery, total:t.total,
      method, received, change:Math.max(0,received-t.total), note:state.note, customer:state.customer,
      orderType:state.orderType, table:state.table, storeName:state.settings.storeName, currency:state.settings.currency, cashier:state.settings.cashier
    };
    // Update local demo inventory only after a successful simulated payment.
    state.previewPinned = false;
    state.cart.forEach(row => { const product = productById(row.productId); if (product) product.stock = Math.max(0, product.stock - row.qty); });
    state.receipts.unshift(receipt);
    currentReceipt = receipt;
    state.cart = []; state.discount = {type:'fixed',value:0}; state.note = ''; state.customer = '';
    persist(); closeModal(); closeCartDrawer(); render(); openReceipt(receipt); toast('Sale completed and receipt created.');
  }

  function openReceipt(receipt) {
    const currency = receipt.currency || state.settings.currency;
    const fmt = value => `${currency} ${Number(value).toFixed(2)}`;
    const lines = receipt.items.map(item => `<div class="flex justify-between gap-3 py-1.5 text-xs"><div class="min-w-0"><div class="font-bold text-slate-800">${item.emoji} ${esc(item.name)}</div><div class="text-[10px] text-slate-500">${item.qty} × ${fmt(item.price)}</div></div><strong class="shrink-0 text-slate-800">${fmt(item.total)}</strong></div>`).join('');
    openModal(`<div class="flex items-center justify-between border-b border-slate-100 px-5 py-4 no-print"><div><h2 class="font-extrabold text-slate-900">Payment successful</h2><p class="text-xs text-slate-500">Transaction ${esc(receipt.id)}</p></div><button data-modal-close class="grid h-9 w-9 place-items-center rounded-xl bg-slate-100 text-xl text-slate-500">×</button></div><div class="max-h-[70vh] overflow-y-auto bg-slate-100 p-4 sm:p-5"><div id="receiptPaper" class="mx-auto max-w-[360px] rounded-xl bg-white p-5 shadow-card"><div class="text-center"><div class="mx-auto mb-2 grid h-11 w-11 place-items-center rounded-2xl bg-blue-600 text-xl text-white">▦</div><h3 class="text-lg font-black text-slate-900">${esc(receipt.storeName)}</h3><p class="mt-1 text-[10px] font-semibold uppercase tracking-[.18em] text-slate-400">Sales receipt</p><p class="mt-3 text-[11px] text-slate-500">${new Date(receipt.createdAt).toLocaleString()}</p><p class="text-[11px] font-bold text-slate-700">${esc(receipt.id)}</p></div><div class="my-4 border-y border-dashed border-slate-300 py-3">${lines}</div><div class="space-y-1.5 text-xs"><div class="flex justify-between text-slate-500"><span>Subtotal</span><span>${fmt(receipt.subtotal)}</span></div><div class="flex justify-between text-slate-500"><span>Discount</span><span>− ${fmt(receipt.discount)}</span></div><div class="flex justify-between text-slate-500"><span>Tax</span><span>${fmt(receipt.tax)}</span></div>${receipt.delivery ? `<div class="flex justify-between text-slate-500"><span>Delivery</span><span>${fmt(receipt.delivery)}</span></div>` : ''}<div class="flex justify-between border-t border-slate-200 pt-2 text-base font-black text-slate-900"><span>Total</span><span>${fmt(receipt.total)}</span></div><div class="flex justify-between pt-1 text-slate-500"><span>Paid via ${esc(receipt.method)}</span><span>${fmt(receipt.received)}</span></div>${receipt.method==='cash' ? `<div class="flex justify-between text-emerald-700"><span>Change</span><strong>${fmt(receipt.change)}</strong></div>` : ''}</div>${receipt.customer ? `<p class="mt-4 text-xs text-slate-600">Customer: ${esc(receipt.customer)}</p>` : ''}${receipt.note ? `<p class="mt-1 text-xs text-slate-500">Note: ${esc(receipt.note)}</p>` : ''}<p class="mt-6 text-center text-xs font-bold text-slate-700">Thank you for your visit!</p><p class="mt-1 text-center text-[9px] text-slate-400">Demo receipt · Not a tax invoice</p></div></div><div class="no-print flex gap-2 p-4"><button id="printReceiptBtn" class="flex-1 rounded-xl border border-slate-200 px-3 py-3 text-sm font-bold text-slate-700">Print receipt</button><button id="newSaleBtn" class="flex-1 rounded-xl bg-blue-600 px-3 py-3 text-sm font-extrabold text-white">Start new sale</button></div>`, {label:'Payment receipt'});
    $('#printReceiptBtn').addEventListener('click', () => window.print());
    $('#newSaleBtn').addEventListener('click', () => { closeModal(); $('#searchInput').focus(); });
  }

  /**
   * In-app help: explains the major screen regions, cashier flows, interaction shortcuts,
   * and demo boundaries so the interface is self-documenting during handoff.
   */
  function openHelpModal() {
    openModal(`<div class="flex items-center justify-between border-b border-slate-100 px-5 py-4"><div><div class="text-[10px] font-extrabold uppercase tracking-[.18em] text-blue-600">Structa POS handbook</div><h2 class="mt-1 text-lg font-black text-slate-900">Quick guide & implementation notes</h2><p class="mt-1 text-xs text-slate-500">A practical guide to the screen, actions, and current demo boundaries.</p></div><button data-modal-close class="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-slate-100 text-xl text-slate-500" aria-label="Close guide">×</button></div>
      <div class="max-h-[72vh] space-y-4 overflow-y-auto p-5">
        <section class="help-section rounded-2xl border border-blue-100 bg-blue-50/70 p-4"><h3 class="text-sm font-extrabold text-blue-900">1. Product workspace</h3><p class="mt-1 text-xs leading-5 text-blue-900/75">Search by product name, SKU, or barcode. Switch categories and Popular, Best Sellers, New, or Offers. Tap a product card to add one unit; use the star to manage favorites. The grid/list control changes the catalog layout.</p></section>
        <section class="help-section rounded-2xl border border-slate-200 p-4"><h3 class="text-sm font-extrabold text-slate-900">2. Live order preview</h3><p class="mt-1 text-xs leading-5 text-slate-600">The full Current order section is hidden until requested. Use the floating cart button to toggle the compact preview, or the separate pin button beside it to open and keep the preview visible. On desktop, pinning docks the preview to the right and reserves space by narrowing the product workspace, so it does not cover product cards. On narrow screens it becomes a right-side drawer. Hover reveals the preview temporarily on desktop; double-clicking the cart button also pins/unpins. Choose Details for the full order drawer. The preview updates from the same cart state as the drawer.</p></section>
        <section class="help-section rounded-2xl border border-slate-200 p-4"><h3 class="text-sm font-extrabold text-slate-900">3. Order details & totals</h3><p class="mt-1 text-xs leading-5 text-slate-600">Choose Dine-in, Takeaway, or Delivery. Add a customer, table, or note in the full cart. Discounts are applied before tax; delivery fee is included for delivery orders. All amounts use the demo settings.</p></section>
        <section class="help-section rounded-2xl border border-slate-200 p-4"><h3 class="text-sm font-extrabold text-slate-900">4. Hold, pay & receipt</h3><p class="mt-1 text-xs leading-5 text-slate-600">Hold saves the current cart for later restoration. Checkout opens the payment simulation. A completed sale creates a local receipt and reduces local demo stock; use Print receipt for the browser print dialog.</p></section>
        <section class="help-section rounded-2xl border border-slate-200 p-4"><h3 class="text-sm font-extrabold text-slate-900">5. Keyboard shortcuts & tooltips</h3><div class="mt-2 grid grid-cols-2 gap-2 text-xs"><div class="rounded-xl bg-slate-50 p-2"><kbd class="font-black">/</kbd><span class="ml-2 text-slate-600">Focus search</span></div><div class="rounded-xl bg-slate-50 p-2"><kbd class="font-black">Ctrl / ⌘ + Enter</kbd><span class="ml-2 text-slate-600">Checkout</span></div><div class="rounded-xl bg-slate-50 p-2"><kbd class="font-black">Esc</kbd><span class="ml-2 text-slate-600">Close dialog/drawer</span></div><div class="rounded-xl bg-slate-50 p-2"><kbd class="font-black">Hover</kbd><span class="ml-2 text-slate-600">Reveal tooltips</span></div></div></section>
        <section class="help-section rounded-2xl border border-amber-200 bg-amber-50 p-4"><h3 class="text-sm font-extrabold text-amber-900">Remarks & demo limitations</h3><ul class="mt-1 list-disc space-y-1 pl-4 text-xs leading-5 text-amber-900/80"><li>Data is stored in this browser using localStorage; it is not synchronized between devices.</li><li>Card and wallet are simulated and do not process real payments.</li><li>Barcode scanners work as keyboard input; specialized device SDKs are not connected.</li><li>Inventory, tax, and receipt records are demo data, not authoritative business records or tax invoices.</li><li>Production deployment requires authenticated APIs, server-side pricing, audit logs, payment-provider integration, and compiled Tailwind assets.</li></ul></section>
      </div><div class="border-t border-slate-100 px-5 py-3 text-[10px] text-slate-400">Guide version 1.3 · FlyonUI demo documentation</div>`, {label:'POS guide', maxWidth:'lg'});
  }

  function setOrderType(type) {
    if (!['dine-in','takeaway','delivery'].includes(type)) return;
    state.orderType = type; persist(); renderCart();
    $$('#orderTypeButtons [data-order-type]').forEach(button => { const active = button.dataset.orderType === type; button.className = `order-type-btn rounded-xl px-3 py-2 text-xs font-bold ${active ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-500 hover:bg-white'}`; });
    $('#mobileOrderType').value = type;
  }

  // ---------------------------------------------------------------------------
  // 08 · Interaction layer: delegated actions, keyboard support, preview behavior.
  // ---------------------------------------------------------------------------
  // Event delegation keeps dynamically rendered product and cart controls working.
  document.addEventListener('click', event => {
    const previewAction = event.target.closest('[data-preview-action]');
    if (previewAction) {
      const action = previewAction.dataset.previewAction;
      if (action === 'pin') {
        const nextPinned = !state.previewPinned;
        setOrderPreviewPinned(nextPinned);
        if (!nextPinned) setOrderPreviewVisible(false);
      }
      else if (action === 'close') {
        if (state.previewPinned) setOrderPreviewPinned(false);
        setOrderPreviewVisible(false);
      } else if (action === 'open-cart') openCartDrawer();
      else if (action === 'checkout') openPaymentModal();
      else if (action === 'hold') holdOrder();
      return;
    }
    const favorite = event.target.closest('[data-favorite]');
    if (favorite) {
      event.stopPropagation(); const product = productById(favorite.dataset.favorite);
      if (product) { product.favorite = !product.favorite; persist(); renderProducts(); }
      return;
    }
    const add = event.target.closest('[data-add-product]');
    if (add) { addToCart(add.dataset.addProduct); return; }
    const category = event.target.closest('[data-category]');
    if (category) { state.category = category.dataset.category; state.showFavorites = false; persist(); renderCategories(); renderProducts(); return; }
    const tab = event.target.closest('[data-tab]');
    if (tab) { state.tab = tab.dataset.tab; persist(); renderProducts(); return; }
    const orderType = event.target.closest('[data-order-type]');
    if (orderType) { setOrderType(orderType.dataset.orderType); return; }
    const cartAction = event.target.closest('[data-cart-action]');
    if (cartAction) {
      const id = cartAction.dataset.productId;
      switch (cartAction.dataset.cartAction) {
        case 'increase': changeQty(id, 1); break;
        case 'decrease': changeQty(id, -1); break;
        case 'remove': state.cart = state.cart.filter(row => row.productId !== id); persist(); renderProducts(); renderCart(); toast('Item removed.'); break;
        case 'clear': if (confirm('Clear all items from the current order?')) clearCart(); break;
        case 'discount': openDiscountModal(); break;
        case 'hold': holdOrder(); break;
        case 'checkout': openPaymentModal(); break;
        case 'notes': openDetailsModal('notes'); break;
        case 'customer': openDetailsModal('customer'); break;
      }
      return;
    }
    const restore = event.target.closest('[data-held-restore]');
    if (restore) { restoreHeldOrder(restore.dataset.heldRestore); return; }
    const delHeld = event.target.closest('[data-held-delete]');
    if (delHeld) { state.heldOrders = state.heldOrders.filter(order => order.id !== delHeld.dataset.heldDelete); persist(); render(); openHeldOrders(); toast('Held order deleted.'); return; }
    const close = event.target.closest('[data-modal-close], [data-close]');
    if (close) { if (close.dataset.close === 'cartDrawer') closeCartDrawer(); else closeModal(); return; }
  });

  $('#searchInput').addEventListener('input', event => { state.query = event.target.value; renderProducts(); });
  $('#searchInput').addEventListener('keydown', event => {
    if (event.key !== 'Enter') return;
    const query = event.target.value.trim().toLowerCase();
    const exact = state.products.find(product => product.barcode.toLowerCase() === query || product.sku.toLowerCase() === query);
    if (exact) { addToCart(exact.id); event.target.select(); }
    else if (query) toast('No exact barcode or SKU match. Showing search results.', 'warning');
  });
  $('#scanHintBtn').addEventListener('click', () => $('#searchInput').focus());
  $('#favoritesBtn').addEventListener('click', () => { state.showFavorites = !state.showFavorites; if (state.showFavorites) state.category = 'All Products'; persist(); renderCategories(); renderProducts(); });
  $('#heldOrdersBtn').addEventListener('click', openHeldOrders);
  $('#settingsBtn').addEventListener('click', openSettingsModal);
  $('#helpBtn').addEventListener('click', openHelpModal);
  const previewWidget = $('#orderPreviewWidget');
  const previewButton = $('#orderPreviewBtn');
  previewWidget.addEventListener('pointerenter', event => {
    if (event.pointerType !== 'mouse' || state.previewPinned) return;
    window.clearTimeout(previewCloseTimer);
    setOrderPreviewVisible(true);
  });
  previewWidget.addEventListener('pointerleave', event => {
    if (event.pointerType === 'mouse') scheduleOrderPreviewHide();
  });
  previewWidget.addEventListener('focusin', () => {
    window.clearTimeout(previewCloseTimer);
    if (!state.previewPinned) setOrderPreviewVisible(true);
  });
  previewWidget.addEventListener('focusout', event => {
    if (!previewWidget.contains(event.relatedTarget)) scheduleOrderPreviewHide();
  });
  previewButton.addEventListener('click', event => {
    // Ignore the second click in a double-click sequence; the dblclick handler owns pinning.
    if (event.detail > 1 || state.previewPinned) return;
    setOrderPreviewVisible(!$('#orderPreviewPanel').classList.contains('is-visible'));
  });
  previewButton.addEventListener('dblclick', event => {
    event.preventDefault();
    setOrderPreviewPinned(!state.previewPinned);
  });
  const setStockFilter = checked => { state.inStockOnly = checked; persist(); renderProducts(); $('#inStockFilter').checked = checked; $('#inStockFilterMobile').checked = checked; };
  const setSaleFilter = checked => { state.onSaleOnly = checked; persist(); renderProducts(); $('#onSaleFilter').checked = checked; $('#onSaleFilterMobile').checked = checked; };
  $('#inStockFilter').addEventListener('change', event => setStockFilter(event.target.checked));
  $('#inStockFilterMobile').addEventListener('change', event => setStockFilter(event.target.checked));
  $('#onSaleFilter').addEventListener('change', event => setSaleFilter(event.target.checked));
  $('#onSaleFilterMobile').addEventListener('change', event => setSaleFilter(event.target.checked));
  $('#viewToggle').addEventListener('click', () => { state.layout = state.layout === 'grid' ? 'list' : 'grid'; persist(); renderProducts(); });
  $('#resetFiltersBtn').addEventListener('click', () => { state.category='All Products'; state.tab='Popular'; state.query=''; state.showFavorites=false; state.inStockOnly=false; state.onSaleOnly=false; $('#searchInput').value=''; persist(); render(); });
  $('#mobileOrderType').addEventListener('change', event => setOrderType(event.target.value));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') { closeModal(); closeCartDrawer(); if (!state.previewPinned) setOrderPreviewVisible(false); }
    if (event.key === '/' && !['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)) { event.preventDefault(); $('#searchInput').focus(); }
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') { event.preventDefault(); if (window.matchMedia('(min-width: 1280px)').matches) openPaymentModal(); else { $('#cartDrawer').classList.remove('hidden'); $('#cartDrawer').classList.add('flex'); } }
  });

  render();
})();
