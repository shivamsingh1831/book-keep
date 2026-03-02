// Components
import CustomForm from '../../../../Molecules/CustomForm';
import SelectCompanyError from './SelectCompanyError';
import { StepNavigationProps } from '../../../../Molecules/CustomStepForm/CustomStepForm';

// Constants
import { selectCompanyConfig } from './helpers/constants';
import IMAGES from '../../../../../Shared/Images';

const SelectCompanyForm = ({ goNext, goBack }: StepNavigationProps) => {
  const isCompanyAvailable = true;
  return (
    <div className="select-company-form">
      {isCompanyAvailable ? (
        <CustomForm
          title={selectCompanyConfig.title}
          fields={selectCompanyConfig.fields}
          schema={selectCompanyConfig.schema}
          onSubmit={() => {
            goNext();
          }}
          submitBtnText={selectCompanyConfig.submitText}
        />
      ) : (
        <SelectCompanyError />
      )}
      <button className="mt-3 pointer backWrap text-center" onClick={goBack}>
        <span>
          <img src={IMAGES.backArrow} alt="back arrow" />
        </span>{' '}
        Go Back
      </button>
    </div>
  );
};

export default SelectCompanyForm;
