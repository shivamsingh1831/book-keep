// Libraries
import { useDispatch } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import { FieldValues } from 'react-hook-form';

// Custom Components
import CustomForm from '../../../Molecules/CustomForm';

// Constants
import {
  AUTH_FORM_TYPE,
  AuthFormType,
} from '../../../../Pages/LandingPage/helpers/constants';
import {
  BUTTON_TEXT,
  MESSAGES,
  ROUTES,
  STRINGS,
} from '../../../../Shared/Constants';
import { resetPasswordFormConfig } from './helpers/constants';
import { STATUS } from '../../../../Shared/enum';
import { FIELD_NAMES } from '../helpers/constants';
import IMAGES from '../../../../Shared/Images';

// Styles
import './ResetPasswordForm.scss';

// Hooks
import useNotification from '../../../../Hooks/useNotification';
import { useResetPasswordMutation } from '../../../../Services/Api/module/auth';
import { updateAuthTokenRedux } from '../../../../Store/Common';

interface ResetPasswordFormProps {
  onFormChange: (formType: AuthFormType) => void;
}

const ResetPasswordForm = ({ onFormChange }: ResetPasswordFormProps) => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const notify = useNotification();

  const { token = STRINGS.EMPTY_STRING } = useParams();
  const [resetPassword, { isLoading }] = useResetPasswordMutation();

  const handleResetPassword = async (data: FieldValues) => {
    try {
      const payload = {
        token,
        password: data?.[FIELD_NAMES.NEW_PASSWORD],
      };
      const res = await resetPassword(payload).unwrap();
      notify(
        res?.message || MESSAGES.NOTIFICATION.PASSWORD_CHANGED_SUCCESSFULLY
      );
      dispatch(updateAuthTokenRedux({ token: res?.access_token }));
      navigate(ROUTES.TALLY_SETUP);
    } catch (error: unknown) {
      notify(
        (error as { data: Error })?.data?.message ||
          MESSAGES.NOTIFICATION.PASSWORD_CHANGE_FAILED,
        {
          type: STATUS.error,
        }
      );
    }
  };

  const handleBack = () => {
    navigate(ROUTES.LANDING_PAGE);
    onFormChange(AUTH_FORM_TYPE.LOGIN);
  };

  return (
    <div className="login-form">
      <CustomForm
        title={resetPasswordFormConfig.title}
        fields={resetPasswordFormConfig.fields}
        schema={resetPasswordFormConfig.schema}
        onSubmit={handleResetPassword}
        disbaleSubmit={isLoading}
        submitBtnText={resetPasswordFormConfig.submitText}
      />
      <button className="verify-email__back-button" onClick={handleBack}>
        <img src={IMAGES.backArrow} alt="back-arrow" />{' '}
        {BUTTON_TEXT.BACK_TO_LOGIN}
      </button>
    </div>
  );
};

export default ResetPasswordForm;
