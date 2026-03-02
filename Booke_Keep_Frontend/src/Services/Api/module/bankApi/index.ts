import api from '../../api';
import { API_END_POINTS, HTTPS_METHODS } from '../../Constants';

export const bankApi = api.injectEndpoints({
  endpoints: (builder) => ({
    getAllBankList: builder.query({
      query: (params) => ({
        url: API_END_POINTS.BANK_LIST,
        method: HTTPS_METHODS.GET,
        params,
      }),
    }),
  }),
});

export const { useGetAllBankListQuery } = bankApi;
