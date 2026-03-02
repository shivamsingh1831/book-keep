// Library
import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';

// Hooks
import { useVerifyEmailMutation } from '../../../../Services/Api/module/auth';

// Constants
import { BUTTON_TEXT, ROUTES, STRINGS } from '../../../../Shared/Constants';

// Components
import CustomButton from '../../../Atoms/CustomButton';
import IMAGES from '../../../../Shared/Images';
import { ICON_SIZE } from '../../../Atoms/CustomForm/CustomInputField/helpers/constants';

const VerifyEmailStatusPage = () => {
  const { token } = useParams();
  const navigate = useNavigate();
  const [isVerified, setIsVerified] = useState(false);
  const [error, setError] = useState(false);

  const [verifyEmail] = useVerifyEmailMutation();

  const verifyUserEmail = async (token: string) => {
    try {
      await verifyEmail(token || STRINGS.EMPTY_STRING).unwrap();
      setIsVerified(true);
    } catch (err) {
      setError(true);
    }
  };

  useEffect(() => {
    if (token) {
      verifyUserEmail(token);
    }
  }, [token]);

  const renderContent = () => {
    if (isVerified) {
      return (
        <>
          <h2 className="text-2xl font-semibold text-dark mb-4">
            {STRINGS.EMAIL_VERIFIED_SUCCESSFULLY}
          </h2>
          <img
            src={IMAGES.approveIcon}
            alt="Verify Email"
            width={ICON_SIZE.VERY_LARGE}
            className="w-24 h-24 mb-4"
          />
          <p className="mb-4 h5">
            {STRINGS.YOU_CAN_NOW_LOG_IN_TO_YOUR_ACCOUNT}
          </p>
          <div className="custom-button">
            <CustomButton
              onClick={() => navigate(ROUTES.LANDING_PAGE)}
              className="btn btn-primary"
            >
              {BUTTON_TEXT.LOGIN}
            </CustomButton>
          </div>
        </>
      );
    }
    if (error) {
      return (
        <>
          <h2 className="text-2xl font-semibold text-red-600 mb-4">
            {STRINGS.VERIFICATION_FAILED}
          </h2>
          <img
            src={IMAGES.crossIcon}
            alt="Verify Email"
            width={ICON_SIZE.VERY_LARGE}
            className="w-24 h-24 mb-4"
          />
          <p className="mb-6 h5">
            {STRINGS.THE_VERIFICATION_LINK_MAY_HAVE_EXPIRED_OR_IS_INVALID}
          </p>
        </>
      );
    }
    return (
      <p className="text-lg text-gray-600">{STRINGS.VERIFYING_YOUR_EMAIL}</p>
    );
  };
  return (
    <div className="flex flex-col items-center justify-center h-screen px-4 text-center pt-5">
      {renderContent()}
    </div>
  );
};

export default VerifyEmailStatusPage;
