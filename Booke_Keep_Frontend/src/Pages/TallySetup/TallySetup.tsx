// Library
import { useState } from 'react';

// Components
import TwoPanelLayout from '../../Components/Template/TwoPanelLayout';
import InfoWithAction from '../../Components/Cells/InfoWithAction';
import TallySetupStepForm from '../../Components/Organisms/TallySetupStepForm';

// Constants
import {
  SliderConfigData,
  TALLY_SETUP_CONFIG,
  TALLY_SETUP_FORM_TYPE,
  TallySetupFormType,
} from './helpers/constants';

const TallySetup = () => {
  const [activeForm, setActiveForm] = useState<TallySetupFormType>(
    TALLY_SETUP_FORM_TYPE.SETUP
  );

  const handleFormChange = (formType: TallySetupFormType) => {
    setActiveForm(formType);
  };

  const formToRender = (formType: TallySetupFormType) => {
    switch (formType) {
      case TALLY_SETUP_FORM_TYPE.CONNECTION_STEP_FORM:
        return <TallySetupStepForm />;

      case TALLY_SETUP_FORM_TYPE.SETUP:
      default:
        return (
          <InfoWithAction
            heading={TALLY_SETUP_CONFIG.FIRST_STEP.HEADING}
            subheading={TALLY_SETUP_CONFIG.FIRST_STEP.SUB_HEADING}
            description={TALLY_SETUP_CONFIG.FIRST_STEP.DESCRIPTION}
            buttonLabel={TALLY_SETUP_CONFIG.FIRST_STEP.BUTTON_LABEL}
            onButtonClick={() =>
              handleFormChange(TALLY_SETUP_FORM_TYPE.CONNECTION_STEP_FORM)
            }
          />
        );
    }
  };
  return (
    <TwoPanelLayout
      leftContent={formToRender(activeForm)}
      slides={SliderConfigData}
    />
  );
};

export default TallySetup;
