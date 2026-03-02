// Components
import CustomForm from '../../../../Molecules/CustomForm';
import { StepNavigationProps } from '../../../../Molecules/CustomStepForm/CustomStepForm';

// Styles
import './CompanyDetailsForm.scss';

// Constants
import IMAGES from '../../../../../Shared/Images';
import { companyDetailsConfig, dummyData } from './helpers/constants';
import { BUTTON_TEXT } from '../../../../../Shared/Constants';

const CompanyDetailsForm = ({ goNext, goBack }: StepNavigationProps) => {
  return (
    <div>
      <CustomForm
        defaultValues={dummyData}
        title={companyDetailsConfig.title}
        fields={companyDetailsConfig.fields}
        schema={companyDetailsConfig.schema}
        onSubmit={goNext}
        submitBtnText={companyDetailsConfig.submitText}
      />
      <button className="text-center pointer mt-3 backWrap" onClick={goBack}>
        <span>
          <img src={IMAGES.backArrow} alt="back arrow" />
        </span>
        {BUTTON_TEXT.GO_BACK}
      </button>
    </div>
  );
};

export default CompanyDetailsForm;
