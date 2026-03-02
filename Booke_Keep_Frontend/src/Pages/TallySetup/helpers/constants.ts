const TALLY_SETUP_FORM_TYPE = {
  SETUP: 'SETUP',
  CONNECTION_STEP_FORM: 'CONNECTION_STEP_FORM',
};
const TALLY_SETUP_CONFIG = {
  FIRST_STEP: {
    HEADING: 'Let’s get you setup',
    SUB_HEADING: 'Your journey starts here',
    DESCRIPTION:
      'We`ll guide you through a few quick steps to personalize your experience. Just a few things to set up before you`re all set!',
    BUTTON_LABEL: 'Get Started',
  },
};

const SliderConfigData = [
  {
    
    title: 'Welcome',
    subtitle: 'To the Platform',
    details: 'This is a cool intro.',
  },
  {
    title: 'Secure',
    subtitle: 'And Fast',
    details: 'Built with security in mind.',
  },
  {
    title: 'Scalable',
    subtitle: 'Future Ready',
    details: 'Supports your growth.',
  },
];

type TallySetupFormType =
  (typeof TALLY_SETUP_FORM_TYPE)[keyof typeof TALLY_SETUP_FORM_TYPE];
export { TALLY_SETUP_FORM_TYPE, TALLY_SETUP_CONFIG, SliderConfigData };
export type { TallySetupFormType };
