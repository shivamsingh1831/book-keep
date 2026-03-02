// Library
import { useCallback, useEffect, useState } from 'react';

// Components
import LoginForm from '../../Components/Organisms/Auth/LoginForm';
import SignupForm from '../../Components/Organisms/Auth/SignupForm';
import ForgotPasswordForm from '../../Components/Organisms/Auth/ForgotPasswordForm';
import VerifyEmail from '../../Components/Organisms/Auth/VerifyEmail';
import TwoPanelLayout from '../../Components/Template/TwoPanelLayout';

// Constants
import {
  AUTH_FORM_TYPE,
  AuthFormType,
  LANDING_PAGE_CONFIG,
} from './helpers/constants';
import ResetPasswordForm from '../../Components/Organisms/Auth/ResetPasswordForm';
import { STRINGS } from '../../Shared/Constants';

interface LandingPageProps {
  isResetPassword?: boolean;
}
const LandingPage = ({ isResetPassword = false }: LandingPageProps) => {
  const [activeForm, setActiveForm] = useState<AuthFormType>(
    AUTH_FORM_TYPE.LOGIN
  );
  const [emailToVerify, setEmailToVerify] = useState<string>(
    STRINGS.EMPTY_STRING
  );

  const handleFormChange = useCallback(
    (formType: AuthFormType) => {
      setActiveForm(formType);
    },
    [setActiveForm]
  );

  const formToRender = (formType: AuthFormType) => {
    switch (formType) {
      case AUTH_FORM_TYPE.LOGIN:
        return <LoginForm onFormChange={handleFormChange} />;
      case AUTH_FORM_TYPE.SIGNUP:
        return (
          <SignupForm
            onFormChange={handleFormChange}
            setEmailToVerify={setEmailToVerify}
          />
        );
      case AUTH_FORM_TYPE.FORGOT_PASSWORD:
        return <ForgotPasswordForm onFormChange={handleFormChange} />;
      case AUTH_FORM_TYPE.VERIFY_EMAIL:
        return (
          <VerifyEmail
            onFormChange={handleFormChange}
            emailToVerify={emailToVerify}
          />
        );
      case AUTH_FORM_TYPE.RESET_PASSWORD:
        return <ResetPasswordForm onFormChange={handleFormChange} />;
      default:
        return <LoginForm onFormChange={handleFormChange} />;
    }
  };

  useEffect(() => {
    if (isResetPassword) {
      handleFormChange(AUTH_FORM_TYPE.RESET_PASSWORD);
    }
  }, [isResetPassword]);

  return (
    <TwoPanelLayout
      leftContent={formToRender(activeForm)}
      slides={LANDING_PAGE_CONFIG}
    />
  );
};

export default LandingPage;
