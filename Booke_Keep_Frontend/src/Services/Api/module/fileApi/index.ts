import api from '../../api';
import {
  API_END_POINTS,
  CRUDRequest,
  GetInvoiceRequest,
  HTTPS_METHODS,
  OnApproveRequest,
  SubmitRequest,
} from '../../Constants';

export const fileApi = api.injectEndpoints({
  endpoints: (builder) => ({
    emailApproval: builder.mutation({
      query: (data) => ({
        url: '',
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    fileUpload: builder.mutation({
      query: (data: FormData) => ({
        url: API_END_POINTS.FILE_UPLOAD,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    deleteFile: builder.mutation({
      query: (data: CRUDRequest) => ({
        url: API_END_POINTS.DELETE_IMAGE,
        method: HTTPS_METHODS.DELETE,
        body: data,
      }),
    }),
    deleteInvoice: builder.mutation({
      query: (data: CRUDRequest) => ({
        url: API_END_POINTS.DELETE_INVOICE,
        method: HTTPS_METHODS.DELETE,
        body: data,
      }),
    }),
    exportToTally: builder.mutation({
      query: (data: CRUDRequest) => ({
        url: API_END_POINTS.EXPORT_TO_TALLY,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    exportToLocal: builder.mutation({
      query: (data: CRUDRequest) => ({
        url: API_END_POINTS.EXPORT_TO_LOCAL,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    onApprove: builder.mutation({
      query: (data: OnApproveRequest) => ({
        url: API_END_POINTS.ON_APPROVE,
        method: HTTPS_METHODS.PATCH,
        body: data,
      }),
    }),
    onSubmit: builder.mutation({
      query: (data: SubmitRequest) => ({
        url: API_END_POINTS.ON_SUBMIT,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    getInvoice: builder.query({
      query: (data: GetInvoiceRequest) => ({
        url: API_END_POINTS.INVOICE_DATA,
        method: HTTPS_METHODS.GET,
        params: data,
      }),
    }),
    editData: builder.query({
      query: (data: CRUDRequest) => ({
        url: API_END_POINTS.EDIT_DATA,
        method: HTTPS_METHODS.GET,
        params: data,
      }),
    }),
    getAllInvoice: builder.query({
      query: (params) => ({
        url: API_END_POINTS.ALL_INVOICES,
        method: HTTPS_METHODS.GET,
        params,
      }),
    }),
    uploadFiles: builder.query({
      query: (params) => ({
        params,
      }),
    }),
    uploadBankStatement: builder.mutation({
      query: (data: FormData) => ({
        url: API_END_POINTS.UPLOAD_BANK_STATEMENTS,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
  }),
});

export const {
  useEmailApprovalMutation,
  useExportToLocalMutation,
  useExportToTallyMutation,
  useFileUploadMutation,
  useOnApproveMutation,
  // useLazyGetInvoiceQuery,
  useGetAllInvoiceQuery,
  useDeleteFileMutation,
  useDeleteInvoiceMutation,
  useEditDataQuery,
  useOnSubmitMutation,
  useUploadFilesQuery,
  useUploadBankStatementMutation,
} = fileApi;
