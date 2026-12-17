import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

export interface PageState {
  slug?: string;
  path?: string;
  title?: string;
}

const initialState: PageState = {
  slug: 'home',
  path: '/',
  title: 'Home',
};

export const pageSlice = createSlice({
  name: 'page',
  initialState,
  reducers: {
    setPage(state, action: PayloadAction<Partial<PageState>>) {
      return { ...state, ...action.payload };
    },
  },
});

export const { setPage } = pageSlice.actions;

export function selectPage(state: { page?: PageState }): PageState {
  return state?.page ?? initialState;
}

export default pageSlice.reducer;
