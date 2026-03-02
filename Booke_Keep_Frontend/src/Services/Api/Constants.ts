import { HTMLInputTypeAttribute } from 'react';
import { ListingStatusPayload } from '../../Components/Molecules/InvoiceList/helpers/enum';
import { SortDirections } from '../../Components/Molecules/CustomTable/helpers/interface';

// eslint-disable-next-line import/prefer-default-export
export const API_BASE_URL: string = import.meta.env.VITE_BASE_URL;
export const API_END_POINTS = {
  HISTORY_LOGS: '/bookkeep/invoice/Unprocessed/',
  FILE_UPLOAD: '/bookkeep/invoice/upload/',
  ON_APPROVE: '/bookkeep/invoice/data/update/',
  INVOICE_DATA: '/bookkeep/invoice/display/',
  ALL_INVOICES: 'bookkeep/invoice/list/all/',
  DELETE_IMAGE: 'bookkeep/invoice/delete/',
  ON_SUBMIT: 'bookkeep/invoice/details/submit/',
  DELETE_INVOICE: 'bookkeep/invoice/data/delete/',
  EXPORT_TO_TALLY: '/bookkeep/invoice/export/tally/',
  EXPORT_TO_LOCAL: 'bookkeep/invoice/export/json/',
  EDIT_DATA: 'bookkeep/invoice/data/edit/',
  SEARCH_INVOICE: 'bookkeep/invoice/search/',
  LOGIN: '/account/login/',
  LOGIN_GOOGLE:
    'https://bookkeepai-backend.projectlabs.in/account/google/login/',
  SIGNUP: '/account/signup/',
  VERIFY_EMAIL: '/account/confirm-email/',
  RESEND_VERIFICATION_EMAIL: '/account/resend-email/',
  RESET_PASSWORD: '/account/forgotpassword/',
  FORGET_PASSWORD: '/account/reset-link/',
  COMPANY_LIST: '/account/add/company/',
  REFRESH_TOKEN: `/account/refresh/token/`,
  BANK_NAME_LIST: '/bank-statements/fetch-all-banks/',
  UPLOAD_BANK_STATEMENTS: '/bank-statements/statement/upload',
  BANK_LIST: '/bank-statements/list',
};

export const HTTPS_METHODS = {
  GET: 'GET',
  POST: 'POST',
  PUT: 'PUT',
  PATCH: 'PATCH',
  DELETE: 'DELETE',
};

export interface FileUploadRequest {
  file: FormData;
}
export interface FileUploadData {
  filePath: string;
  invoiceId: number;
}
export interface FileUploadResponse {
  message?: string;
  data: FileUploadData;
}

export interface OnApproveRequest {
  invoiceId: string;
  category: string;
  title: string;
  value: string;
  itemId: string | null;
  approvedForAll: boolean;
  companyName: string;
}

export interface GetInvoiceRequest {
  filePath: string;
  invoiceId: number;
  fileType: string;
  ocrType: number;
  // signal?: AbortSignal;
}

export interface FieldValue {
  value: string | null;
  confidenceScore: number;
  approved: boolean;
  regex?: RegExp;
  required?: boolean;
  valueType?: HTMLInputTypeAttribute;
  currency?: { value: string; isApproved?: boolean };
}

export interface ExtractedData {
  [sectionKey: string]: DynamicField;
}

export interface DynamicFieldArrayItem {
  id: number;
  [key: string]: DynamicField | number;
}

export type DynamicField = FieldValue | ExtractedData | DynamicFieldArrayItem[];

export interface ExtractedDataResponse {
  id: number;
  mediaUrl: string;
  fileUrl: string | null;
  createdAt: string;
  type: string;
  approved: boolean;
  data: ExtractedData;
}

export interface ErrorData {
  message: string;
  errorId?: number;
}
export interface CommonErrorResponse {
  status: number;
  data: ErrorData;
}
export interface InvoiceFields {
  shipping?: FieldValue;
  serviceCharge?: FieldValue;
  // Add other possible fields here
}

export interface CRUDRequest {
  invoiceId?: number;
  invoiceIds?: number[];
  companyName?: string | null;
  page?: number | null;
  status?: ListingStatusPayload | null; // updated here
  search?: string;
  sortKey?: string | null;
  sortDirection?: SortDirections | null;
  company?: string | null;
}
export interface SubmitRequest {
  invoiceId: number;
  isApproved: boolean;
  data: ExtractedData;
}

export interface LoginData {
  email?: string;
  password?: string;
  LoginType: number;
  googleToken?: string;
}

export interface RegisterData {
  name: string;
  email: string;
  password: string;
}

export interface SearchRequest {
  search: string;
}

export const API_RESPONSE_STATUS_CODE = {
  NOT_ACCEPTABLE: 406,
};
export interface CellData {
  value: string | number | null;
  confidence?: number;
  approved?: boolean;
}
