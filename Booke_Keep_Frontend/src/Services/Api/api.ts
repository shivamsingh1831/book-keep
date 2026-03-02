import {
  createApi,
  fetchBaseQuery,
  BaseQueryFn,
  BaseQueryApi,
} from '@reduxjs/toolkit/query/react';
import type { RootState } from '../../Store';
import { API_BASE_URL, API_END_POINTS, HTTPS_METHODS } from './Constants';
import { setLoading } from '../../Store/Loader';
import {
  setCompanyLists,
  setCompanyName,
  setIp,
  setPortNO,
  setShowCompany,
  updateAuthState,
  updateAuthTokenRedux,
} from '../../Store/Common';
import { DEFAULT_AUTH_STATE, ERROR, REQUEST } from '../../Shared/Constants';

const clearAuth = (api: BaseQueryApi) => {
  api.dispatch(updateAuthTokenRedux({ token: null }));
  api.dispatch(updateAuthState(DEFAULT_AUTH_STATE));
  api.dispatch(setPortNO(''));
  api.dispatch(setIp(''));
  api.dispatch(setCompanyName(''));
  api.dispatch(setCompanyLists(''));
  api.dispatch(setShowCompany(false));
};

const baseQuery: BaseQueryFn = fetchBaseQuery({
  baseUrl: API_BASE_URL,
  prepareHeaders: (headers, { getState }) => {
    const state = getState() as RootState;
    const { token } = state.common;

    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }

    return headers;
  },
});

let isRefreshing = false;
let failedQueue: Array<{
  resolve: (value: any) => void;
  reject: (reason?: any) => void;
}> = [];

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach(({ resolve, reject }) => {
    if (error) {
      reject(error);
    } else {
      resolve(token);
    }
  });

  failedQueue = [];
};

const isErrorWithStatus = (error: any): error is { status: number } => {
  return (
    error &&
    typeof error === 'object' &&
    'status' in error &&
    typeof error.status === 'number'
  );
};

const baseQueryWithInterceptor: BaseQueryFn = async (
  args,
  api,
  extraOptions
) => {
  api.dispatch(setLoading(true));

  try {
    let result = await baseQuery(args, api, extraOptions);

    if (
      result.error &&
      isErrorWithStatus(result.error) &&
      result.error.status === 401
    ) {
      const state = api.getState() as RootState;
      const refreshToken = state.common.refresh;

      if (!refreshToken) {
        clearAuth(api);
        return {
          error: {
            status: 401,
            data: { message: REQUEST.LOGIN },
          },
        };
      }

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then(() => {
            return baseQuery(args, api, extraOptions);
          })
          .catch(() => {
            return {
              error: {
                status: 401,
                data: { message: REQUEST.SESSION },
              },
            };
          });
      }

      isRefreshing = true;

      try {
        const refreshResult = await baseQuery(
          {
            url: API_END_POINTS.REFRESH_TOKEN,
            method: HTTPS_METHODS.POST,
            body: { refresh_token: refreshToken },
          },
          api,
          extraOptions
        );

        if (refreshResult.error || !refreshResult.data) {
          clearAuth(api);
          processQueue(new Error(REQUEST.SESSION), null);
          return {
            error: {
              status: 401,
              data: { message: REQUEST.SESSION },
            },
          };
        }

        const refreshData = refreshResult.data as any;
        const newToken = refreshData.access_token || refreshData.token;

        if (!newToken) {
          clearAuth(api);
        }

        api.dispatch(updateAuthTokenRedux({ token: newToken }));
        api.dispatch(
          updateAuthState({
            access: newToken,
            refresh: refreshData.refresh_token || refreshToken,
          })
        );

        processQueue(null, newToken);
        result = await baseQuery(args, api, extraOptions);
      } catch (refreshError) {
        clearAuth(api);
        processQueue(refreshError, null);
        return {
          error: {
            status: 401,
            data: { message: REQUEST.SESSION },
          },
        };
      } finally {
        isRefreshing = false;
      }
    }

    return result;
  } catch (error) {
    return {
      error: {
        status:ERROR.FETCH,
        error: String(error),
      },
    };
  } finally {
    api.dispatch(setLoading(false));
  }
};

const api = createApi({
  baseQuery: baseQueryWithInterceptor,
  endpoints: () => ({}),
  tagTypes: [],
  keepUnusedDataFor: 60,
});

export default api;
