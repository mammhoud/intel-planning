import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

export interface SiteState {
  theme?: string;
}

const initialState: SiteState = {
  theme: 'light',
};

export const siteSlice = createSlice({
  name: 'site',
  initialState,
  reducers: {
    setTheme(state, action: PayloadAction<string>) {
      state.theme = action.payload;
    },
  },
});

export const { setTheme } = siteSlice.actions;

export function selectSiteTheme(state: { site?: SiteState }): string {
  return state?.site?.theme ?? 'light';
}

export default siteSlice.reducer;
