// Constants
import {
  AUTH_FORM_TYPE,
  AuthFormType,
} from '../../../../Pages/LandingPage/helpers/constants';
import { STATUS } from '../../../../Shared/enum';
import { BUTTON_TEXT, MESSAGES } from '../../../../Shared/Constants';
import IMAGES from '../../../../Shared/Images';
import { VERIFY_EMAIL_CONFIG } from './helpers/constants';

// Styles
import './VerifyEmail.scss';

// Hooks
import useNotification from '../../../../Hooks/useNotification';
import { useResendVerificationEmailMutation } from '../../../../Services/Api/module/auth';

interface VerifyEmailProps {
  onFormChange: (formType: AuthFormType) => void;
  emailToVerify: string;
}

const VerifyEmail = ({ onFormChange, emailToVerify }: VerifyEmailProps) => {
  const notify = useNotification();
  const [resendVerificationEmail] = useResendVerificationEmailMutation();

  const handleResend = async () => {
    try {
      const res = await resendVerificationEmail({
        email: emailToVerify,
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
    <div className="verify-email">
      <h2 className="verify-email__title">{VERIFY_EMAIL_CONFIG.TITLE}</h2>
      <p className="verify-email__description">
        {VERIFY_EMAIL_CONFIG.SUB_TITLE}
      </p>

      <button className="verify-email__resend-button" onClick={handleResend}>
        {BUTTON_TEXT.RESEND_EMAIL}
      </button>

      <button
        className="verify-email__back-button"
        onClick={() => onFormChange(AUTH_FORM_TYPE.LOGIN)}
      >
        <img src={IMAGES.backArrow} alt="back-arrow" />{' '}
        {BUTTON_TEXT.BACK_TO_LOGIN}
      </button>
    </div>
  );
};

export default VerifyEmail;
