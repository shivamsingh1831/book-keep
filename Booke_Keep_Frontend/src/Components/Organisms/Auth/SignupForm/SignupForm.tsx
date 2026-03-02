// Library
import { Dispatch, SetStateAction } from 'react';
import { FieldValues } from 'react-hook-form';

// Custom component
import CustomForm from '../../../Molecules/CustomForm';

// Constants
import {
  AUTH_FORM_TYPE,
  AuthFormType,
} from '../../../../Pages/LandingPage/helpers/constants';
import { BUTTON, BUTTON_TEXT, MESSAGES } from '../../../../Shared/Constants';
import { STATUS } from '../../../../Shared/enum';
import { signupFormConfig } from './helpers/constants';

// Styles
import './SignupForm.scss';

// Hooks
import useNotification from '../../../../Hooks/useNotification';
import { useRegisterMutation } from '../../../../Services/Api/module/auth';

interface SignupFormProps {
  onFormChange: (formType: AuthFormType) => void;
  setEmailToVerify: Dispatch<SetStateAction<string>>;
}
const SignupForm = ({ onFormChange, setEmailToVerify }: SignupFormProps) => {
  const notify = useNotification();
  const [signupUser, { isLoading }] = useRegisterMutation();

  const handleSignup = async (data: FieldValues) => {
    try {
      const payload = {
        email: data.email,
        name: data.name,
        password: data.password,
      };
      const res = await signupUser(payload).unwrap();
      setEmailToVerify(data?.email);
      notify(res?.message || MESSAGES.NOTIFICATION.REGISTER_SUCCESS);
      onFormChange(AUTH_FORM_TYPE.VERIFY_EMAIL);
    } catch (error: unknown) {
      notify(
        (error as { data: Error })?.data?.message ||
          MESSAGES.NOTIFICATION.REGISTER_ERROR,
        {
          type: STATUS.error,
        }
      );
    }
  };

  const handleOnLoginClick = () => {
    onFormChange(AUTH_FORM_TYPE.LOGIN);
  };

  return (
    <div className="signup-form">
      <CustomForm
        title="Sign Up"
        fields={signupFormConfig.fields}
        schema={signupFormConfig.schema}
        onSubmit={handleSignup}
        disbaleSubmit={isLoading}
        submitBtnText={signupFormConfig.submitText}
      />
      <div className="signup-form__secondary-actions">
        <div className="signup-form__signup-prompt">
          <span>{BUTTON_TEXT.ALREADY_HAVE_ACCOUNT}</span>
          <button
            type={BUTTON.BUTTON_TYPE.button}
            onClick={handleOnLoginClick}
            className="signup-form__signup-button"
          >
            {BUTTON_TEXT.LOGIN}
          </button>
        </div>
      </div>
    </div>
  );
};

export default SignupForm;
