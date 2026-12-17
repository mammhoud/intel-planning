import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

export interface ConfigState {
  siteName?: string;
  siteUrl?: string;
  theme?: string;
  nav?: { home?: boolean; contact?: boolean; cta?: { label?: string; url?: string } };
}

const initialState: ConfigState = {
  siteName: 'Operit Custom Platform Research',
  siteUrl: 'https://structa.cloud',
  theme: 'light',
  nav: {
    home: true,
    contact: true,
    cta: { label: 'Browse events', url: '/events/' },
  },
};

export const configSlice = createSlice({
  name: 'config',
  initialState,
  reducers: {
    setConfig(state, action: PayloadAction<Partial<ConfigState>>) {
      return { ...state, ...action.payload };
    },
    setTheme(state, action: PayloadAction<string>) {
      state.theme = action.payload;
    },
  },
});

export const { setConfig, setTheme } = configSlice.actions;

export function selectConfig(state: { config?: ConfigState }): ConfigState {
  return state?.config ?? initialState;
}

export default configSlice.reducer;
