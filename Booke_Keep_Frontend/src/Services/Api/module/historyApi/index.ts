import api from '../../api';
import { API_END_POINTS } from '../../Constants';

export const userApi = api.injectEndpoints({
  endpoints: (builder) => ({
    getHistory: builder.query({
      query: (data) => ({
        url: API_END_POINTS.HISTORY_LOGS,
        method: 'GET',
        params: data,
      }),
    }),
  }),
  overrideExisting: false,
});

export const { useGetHistoryQuery } = userApi;
