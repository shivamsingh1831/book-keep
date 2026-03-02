import CustomStepForm, {
  StepNavigationProps,
} from '../../Molecules/CustomStepForm/CustomStepForm';
import CompanyDetailsForm from './TallyForms/CompanyDetailsForm';
import ConnectToTally from './TallyForms/ConnectToTally';
import SelectCompanyForm from './TallyForms/SelectCompanyForm';

const stepConfig = [
  {
    title: 'Connect to Tally',
    component: (props: StepNavigationProps) => <ConnectToTally {...props} />,
  },
  {
    title: 'Select Company',
    component: (props: StepNavigationProps) => <SelectCompanyForm {...props} />,
  },
  {
    title: 'Company Details',
    component: (props: StepNavigationProps) => (
      <CompanyDetailsForm {...props} />
    ),
  },
];

const TallySetupStepForm = () => {
  return <CustomStepForm steps={stepConfig} />;
};

export default TallySetupStepForm;
