import { configureStore } from '@reduxjs/toolkit';
import productsReducer from './productsSlice';
import configReducer from './configSlice';
import siteReducer from './siteSlice';
import pageReducer from './pageSlice';
import toastReducer from './toastSlice';

export const store = configureStore({
  reducer: {
    products: productsReducer,
    config: configReducer,
    site: siteReducer,
    page: pageReducer,
    toast: toastReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

declare global {
  interface Window {
    // Loose store surface used by existing inline project handlers. This is
    // intentionally untyped enough to bypass the project's own slice-state
    // mismatches in this Astro shell while still giving handlers a stable API.
    __reduxStore?: {
      getState: () => unknown;
      dispatch: (action: unknown) => unknown;
      subscribe: (listener: () => void) => () => void;
    } | undefined;
  }
}

if (typeof window !== 'undefined') {
  // eslint-disable-next-line no-underscore-dangle
  window.__reduxStore = {
    getState: store.getState,
    dispatch: store.dispatch,
    subscribe: store.subscribe,
  };
}
