import { createSlice } from '@reduxjs/toolkit';

export interface SocketFile {
  id: number;
  status?: number;
  percentage?: string;
  invoiceNo?: string;
  vendor?: string;
  amount?: number;
  date?: string;
  fileName?: string;
  // Add any other properties that your socket files might have
  [key: string]: unknown;
}

interface CompanyList {
  name: string;
  guid?: string;
  startingFrom?: string;
}

interface CommonState {
  ip: string;
  portNo: string;
  refresh: string | null;
  access: string | null;
  id: string | null;
  token: string | null;
  fileUploaded: boolean;
  companyName: string | null;
  showCompany: boolean;
  companyLists: CompanyList[];
  socketFiles: SocketFile[];
}
const initialState: CommonState = {
  ip: '',
  portNo: '',
  refresh: null,
  access: null,
  id: null,
  token: null,
  fileUploaded: false,
  companyName: null,
  showCompany: false,
  companyLists: [],
  socketFiles: [],
};

const common = createSlice({
  name: 'common',
  initialState,
  reducers: {
    setIp: (state, action) => {
      state.ip = action.payload;
    },
    setPortNO: (state, action) => {
      state.portNo = action.payload;
    },
    updateAuthState: (state, action) => {
      state.refresh = action.payload.refresh;
      state.access = action.payload.access;
      state.id = action.payload.id;
    },
    updateAuthTokenRedux: (state, action) => {
      state.token = action.payload.token;
    },
    setFileUploaded: (state, action) => {
      state.fileUploaded = action.payload;
    },
    setShowCompany: (state, action) => {
      state.showCompany = action.payload;
    },
    setCompanyName: (state, action) => {
      state.companyName = action.payload;
    },
    setCompanyLists: (state, action) => {
      state.companyLists = action.payload;
    },
    setSocketFiles: (state, action) => {
      state.socketFiles = action.payload;
    },
  },
});
export const {
  setSocketFiles,
  setIp,
  setPortNO,
  updateAuthState,
  updateAuthTokenRedux,
  setFileUploaded,
  setCompanyName,
  setCompanyLists,
  setShowCompany,
} = common.actions;

export default common.reducer;
