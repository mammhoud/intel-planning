import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

export interface Product {
  id: string;
  slug: string;
  name: string;
  title?: string;
  description?: string;
  price?: number;
  currency?: string;
  image?: string;
  featured?: boolean;
  href?: string;
  tagline?: string;
}

export type ProductCard = Product;

interface ProductsState {
  items: Product[];
  selected: string | null;
  loaded: boolean;
  error: string | null;
}

const initialState: ProductsState = {
  items: [],
  selected: null,
  loaded: false,
  error: null,
};

export const productsSlice = createSlice({
  name: 'products',
  initialState,
  reducers: {
    hydrateProducts(state, action: PayloadAction<Product[]>) {
      state.items = action.payload;
      state.loaded = true;
      state.error = null;
    },
    selectProduct(state, action: PayloadAction<string | null>) {
      state.selected = action.payload;
    },
    markLoaded(state) {
      state.loaded = true;
    },
    markErrored(state, action: PayloadAction<string>) {
      state.error = action.payload;
      state.loaded = true;
    },
  },
});

export const { hydrateProducts, selectProduct, markLoaded, markErrored } = productsSlice.actions;

export function selectProducts(state: { products?: ProductsState }): Product[] {
  return state?.products?.items ?? [];
}

export function selectProductsLoaded(state: { products?: ProductsState }): boolean {
  return state?.products?.loaded ?? false;
}

export function selectSelectedProduct(state: { products?: ProductsState }): Product | null {
  const slice = state?.products;
  if (!slice) return null;
  const id = slice.selected ?? null;
  if (!id) return null;
  return slice.items.find((item) => item.id === id) ?? slice.items.find((item) => item.slug === id) ?? null;
}

export default productsSlice.reducer;
