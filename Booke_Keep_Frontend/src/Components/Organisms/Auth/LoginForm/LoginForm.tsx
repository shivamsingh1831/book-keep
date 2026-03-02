import { useAuth0 } from '@auth0/auth0-react';
import { useDispatch } from 'react-redux';
import { useCallback, useState } from 'react';
import { FieldValues } from 'react-hook-form';

import DividerWithText from '../../../Atoms/OrDivider';
import CustomForm from '../../../Molecules/CustomForm';

import IMAGES from '../../../../Shared/Images';
import {
  AUTH_FORM_TYPE,
  AuthFormType,
} from '../../../../Pages/LandingPage/helpers/constants';
import {
  BUTTON,
  BUTTON_TEXT,
  EMAIL_NOT_VERIFIED,
  MESSAGES,
  SOCIAL_LOGIN_TYPES,
  STRINGS,
  LOGIN_TYPE,
  LABEL,
} from '../../../../Shared/Constants';
import { loginFormConfig } from './helpers/constants';
import { STATUS } from '../../../../Shared/enum';

import './LoginForm.scss';

import {
  useLoginMutation,
  useResendVerificationEmailMutation,
} from '../../../../Services/Api/module/auth';

import useNotification from '../../../../Hooks/useNotification';
import {
  updateAuthState,
  updateAuthTokenRedux,
} from '../../../../Store/Common';
import { setLoading } from '../../../../Store/Loader';

interface LoginFormProps {
  onFormChange: (formType: AuthFormType) => void;
}

const LoginForm = ({ onFormChange }: LoginFormProps) => {
  const dispatch = useDispatch();

  const notify = useNotification();
  const [resendVerificationEmail] = useResendVerificationEmailMutation();
  const [sendVerificationData, setSendVerificationData] = useState({
    show: false,
    email: STRINGS.EMPTY_STRING,
  });

  const [loginUser, { isLoading }] = useLoginMutation();

  const { loginWithPopup, getIdTokenClaims } = useAuth0();

  const handleLogin = async (data: FieldValues) => {
    try {
      const payload = {
        email: data.email,
        password: data.password,
        LoginType: LOGIN_TYPE.LOGIN,
      };
      const res = await loginUser(payload).unwrap();
      notify(res?.message || MESSAGES.NOTIFICATION.LOG_IN_SUCCESS);
      dispatch(updateAuthTokenRedux({ token: res?.access_token }));
      dispatch(updateAuthState({ refresh: res?.refresh_token }));
    } catch (error: unknown) {
      const errorMessage = (error as { data: Error })?.data?.message;
      if (errorMessage === EMAIL_NOT_VERIFIED) {
        setSendVerificationData({ show: true, email: data.email });
      }
      notify(errorMessage || MESSAGES.NOTIFICATION.LOG_IN_ERROR, {
        type: STATUS.error,
      });
    }
  };

  const secondaryAction = useCallback(() => {
    const handleForgotPasswordClick = () => {
      onFormChange(AUTH_FORM_TYPE.FORGOT_PASSWORD);
    };

    return (
      <button
        type={BUTTON.BUTTON_TYPE.button}
        onClick={handleForgotPasswordClick}
        className="forgot-btn login-form__forgot-password"
      >
        {BUTTON_TEXT.FORGOT_PASSWORD}
      </button>
    );
  }, [onFormChange]);

  // const signInWithGoogle = async () => {
  //   try {
  //     dispatch(setLoading(true));
  //     await loginWithPopup({
  //       authorizationParams: {
  //         connection: SOCIAL_LOGIN_TYPES.GOOGLE_LOGIN,
  //         prompt: LABEL.LOGIN,
  //       },
  //     });

  //     const idToken = (await getIdTokenClaims())?.__raw;

  //     const payload = {
  //       LoginType: LOGIN_TYPE.GOOGLE_LOGIN,
  //       googleToken: idToken,
  //     };

  //     const res = await loginUser(payload).unwrap();

  //     notify(res?.message || MESSAGES.NOTIFICATION.LOG_IN_SUCCESS);
  //     dispatch(updateAuthTokenRedux({ token: res?.access_token }));
  //     dispatch(updateAuthState({ refresh: res?.refresh_token }));

  //     dispatch(setLoading(false));
  //   } catch (error) {
  //     const errorMessage = (error as { data: Error })?.data?.message;
  //     notify(errorMessage || MESSAGES.NOTIFICATION.LOG_IN_ERROR, {
  //       type: STATUS.error,
  //     });
  //     dispatch(setLoading(false));
  //   }
  // };

  const signInWithGoogle = async () => {
    try {
      const authDomain = import.meta.env.VITE_AUTH_PROVIDER_DOMAIN;
      const authClientId = import.meta.env.VITE_AUTH_PROVIDER_CLIENT_ID;

      if (!authDomain || !authClientId) {
        notify('Auth provider config missing. Please set Auth0 env values.', {
          type: STATUS.error,
        });
        return;
      }

      dispatch(setLoading(true));

      await loginWithPopup({
        authorizationParams: {
          connection: SOCIAL_LOGIN_TYPES.GOOGLE_LOGIN,
          prompt: LABEL.LOGIN,
          scope: 'openid profile email',
        },
      });

      const idToken = (await getIdTokenClaims())?.__raw;

      if (!idToken) {
        notify('Unable to fetch Google token. Please try again.', {
          type: STATUS.error,
        });
        return;
      }

      const payload = {
        LoginType: LOGIN_TYPE.GOOGLE_LOGIN,
        googleToken: idToken,
      };

      const res = await loginUser(payload).unwrap();

      notify(res?.message || MESSAGES.NOTIFICATION.LOG_IN_SUCCESS);
      dispatch(updateAuthTokenRedux({ token: res?.access_token }));
      dispatch(updateAuthState({ refresh: res?.refresh_token }));
    } catch (error: unknown) {
      const errorMessage = (error as { data: Error })?.data?.message;
      notify(errorMessage || MESSAGES.NOTIFICATION.LOG_IN_ERROR, {
        type: STATUS.error,
      });
    } finally {
      dispatch(setLoading(false));
    }
  };

  const handleResend = async () => {
    try {
      const res = await resendVerificationEmail({
        email: sendVerificationData?.email,
      }).unwrap();
      notify(
        res?.message || MESSAGES.NOTIFICATION.RESEND_VERIFICATION_EMAIL_ERROR
      );
    } catch (error: unknown) {
      notify(
        (error as { data: Error })?.data?.message ||
          MESSAGES.NOTIFICATION.RESEND_VERIFICATION_EMAIL_ERROR,
        {
          type: STATUS.error,
        }
      );
    }
  };

  return (
    <div className="login-form">
      <CustomForm
        title={loginFormConfig.title}
        fields={loginFormConfig.fields}
        schema={loginFormConfig.schema}
        onSubmit={handleLogin}
        secondaryAction={secondaryAction()}
        disbaleSubmit={isLoading}
        secondaryButtonText={
          sendVerificationData?.show
            ? STRINGS.RESEND_VERIFICATION_LINK
            : STRINGS.EMPTY_STRING
        }
        handleSecondaryButtonClick={handleResend}
        submitBtnText={loginFormConfig.submitText}
      />
      <div className="login-form__secondary-actions">
        <DividerWithText />
        <button
          onClick={signInWithGoogle}
          className="login-form__google-signin"
        >
          <img src={IMAGES.googleIcon} alt="googleicon" />
          {BUTTON_TEXT.SIGN_IN_WITH_GOOGLE}
        </button>
        <div className="login-form__signup-prompt">
          <span>{BUTTON_TEXT.DONT_HAVE_ACCOUNT}</span>
          <button
            onClick={() => onFormChange(AUTH_FORM_TYPE.SIGNUP)}
            className="login-form__signup-button"
          >
            {BUTTON_TEXT.SIGN_UP}
          </button>
        </div>
      </div>
    </div>
  );
};

export default LoginForm;
