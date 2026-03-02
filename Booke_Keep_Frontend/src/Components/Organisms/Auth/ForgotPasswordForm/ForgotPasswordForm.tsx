// Library
import { FieldValues } from 'react-hook-form';

// Custom Components
import CustomForm from '../../../Molecules/CustomForm';

// Constants
import {
  AUTH_FORM_TYPE,
  AuthFormType,
} from '../../../../Pages/LandingPage/helpers/constants';
import { BUTTON, BUTTON_TEXT, MESSAGES } from '../../../../Shared/Constants';
import IMAGES from '../../../../Shared/Images';
import { forgotPasswordFormConfig } from './helpers/constants';
import { STATUS } from '../../../../Shared/enum';

// Services
import { useForgetPasswordMutation } from '../../../../Services/Api/module/auth';

// Hooks
import useNotification from '../../../../Hooks/useNotification';

interface ForgotPasswordFormProps {
  onFormChange: (formType: AuthFormType) => void;
}

const ForgotPasswordForm = ({ onFormChange }: ForgotPasswordFormProps) => {
  const notify = useNotification();
  const [forgetPassword, { isLoading }] = useForgetPasswordMutation();

  const handleForgotPassword = async (data: FieldValues) => {
    try {
      const payload = {
        email: data.email,
      };
      const res = await forgetPassword(payload).unwrap();
      notify(res?.message || MESSAGES.NOTIFICATION.LOG_IN_SUCCESS);
    } catch (error: unknown) {
      const errorMessage = (error as { data: Error })?.data?.message;
      notify(
        errorMessage || MESSAGES.NOTIFICATION.FORGET_PASSWORD_LINK_SEND_ERROR,
        {
          type: STATUS.error,
        }
      );
    }
  };

  const handleBackToLogin = () => {
    onFormChange(AUTH_FORM_TYPE.LOGIN);
  };

  const secondaryAction = () => {
    return (
      <button
        className="backtologin"
        onClick={handleBackToLogin}
        type={BUTTON.BUTTON_TYPE.button}
      >
        <img src={IMAGES.backArrow} alt="back to login" />{' '}
        {BUTTON_TEXT.BACK_TO_LOGIN}
      </button>
    );
  };
  return (
    <div className="forgot-password-form">
      <CustomForm
        title={forgotPasswordFormConfig.title}
        fields={forgotPasswordFormConfig.fields}
        schema={forgotPasswordFormConfig.schema}
        disbaleSubmit={isLoading}
        onSubmit={handleForgotPassword}
        submitBtnText={forgotPasswordFormConfig.submitText}
      />
      <div className="backtologin-out">{secondaryAction()}</div>
    </div>
  );
};

export default ForgotPasswordForm;
