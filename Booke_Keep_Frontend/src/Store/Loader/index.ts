import { createSlice } from '@reduxjs/toolkit';

const loader = createSlice({
  name: 'loader',
  initialState: { isLoading: false, ip: 12 ,  uploadedFiles: [], },
  reducers: {
    setIp: (state, action) => {
      state.ip = action.payload;
    },
    setLoading: (state, action) => ({
      ...state,
      isLoading: action.payload,
    }),
    setUploadedFiles: (state, action) => {
      state.uploadedFiles = action.payload;
    },
  },
});

export const { setLoading, setIp, setUploadedFiles } = loader.actions;

export default loader.reducer;
