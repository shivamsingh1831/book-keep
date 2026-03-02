import CustomForm from '../../../../Molecules/CustomForm';
import { StepNavigationProps } from '../../../../Molecules/CustomStepForm/CustomStepForm';
import { connectToTallyConfig } from './helpers/constants';

const ConnectToTally = ({ goNext }: StepNavigationProps) => {
  return (
    <div>
      <CustomForm
        title={connectToTallyConfig.title}
        fields={connectToTallyConfig.fields}
        schema={connectToTallyConfig.schema}
        onSubmit={goNext}
        submitBtnText={connectToTallyConfig.submitText}
      />
    </div>
  );
};

export default ConnectToTally;
