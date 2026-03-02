import { CONTENT_TYPE } from '../../../../Shared/Constants';
import { buildTallyUrl } from '../helpers/Contant';
import api from '../../api';
import {
  API_END_POINTS,
  HTTPS_METHODS,
  LoginData,
  RegisterData,
} from '../../Constants';

export const authApi = api.injectEndpoints({
  endpoints: (builder) => ({
    login: builder.mutation({
      query: (data: LoginData) => ({
        url: API_END_POINTS.LOGIN,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    loginGoogle: builder.mutation({
      query: () => ({
        url: API_END_POINTS.LOGIN_GOOGLE,
        method: HTTPS_METHODS.GET,
      }),
    }),
    register: builder.mutation({
      query: (data: RegisterData) => ({
        url: API_END_POINTS.SIGNUP,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    verifyEmail: builder.mutation({
      query: (token: string) => ({
        url: `${API_END_POINTS.VERIFY_EMAIL}/${token}/`,
        method: HTTPS_METHODS.POST,
      }),
    }),
    resendVerificationEmail: builder.mutation({
      query: (data: { email: string }) => ({
        url: API_END_POINTS.RESEND_VERIFICATION_EMAIL,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    resetPassword: builder.mutation({
      query: (data: { token: string; password: string }) => ({
        url: API_END_POINTS.RESET_PASSWORD,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
    fetchTallyData: builder.mutation({
      query: (data) => {
        return {
          url: buildTallyUrl(data.ip, data.port),
          method: HTTPS_METHODS.POST,
          headers: {
            'Content-Type': CONTENT_TYPE.XML,
          },
          responseHandler: (response: any) => response.text(),
          body: data.step as string,
        };
      },
    }),
    companyList: builder.mutation({
      query: (data) => ({
        url: API_END_POINTS.COMPANY_LIST,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),

    forgetPassword: builder.mutation({
      query: (data: { email: string }) => ({
        url: API_END_POINTS.FORGET_PASSWORD,
        method: HTTPS_METHODS.POST,
        body: data,
      }),
    }),
  }),
});

export const {
  useLoginMutation,
  useLoginGoogleMutation,
  useRegisterMutation,
  useVerifyEmailMutation,
  useResetPasswordMutation,
  useForgetPasswordMutation,
  useResendVerificationEmailMutation,
  useFetchTallyDataMutation,
  useCompanyListMutation,
} = authApi;
