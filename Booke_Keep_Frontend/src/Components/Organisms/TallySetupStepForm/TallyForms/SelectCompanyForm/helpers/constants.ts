// Library
import * as yup from 'yup';

// Constants
import { FormConfig } from '../../../../../Molecules/CustomForm/helpers/types';
import {
  TALLY_FIELD_NAMES,
  TALLY_FIELDS_LABELS,
} from '../../../helpers/constants';
import { FORM_FIELDS_TYPES } from '../../../../../../Shared/Constants';

// Utility
import { getRequiredFieldMessage } from '../../../../../Molecules/CustomForm/helpers/utils';

const selectCompanyConfig: FormConfig = {
  title: 'Select Your Company',
  fields: [
    {
      name: TALLY_FIELD_NAMES.SELECT_ORGANIZATION,
      label: TALLY_FIELDS_LABELS.SELECT_ORGANIZATION,
      type: FORM_FIELDS_TYPES.SELECT,
      options: ['Admin', 'User', 'Manager'],
    }, // Example of select
  ],
  schema: yup.object().shape({
    [TALLY_FIELD_NAMES.SELECT_ORGANIZATION]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.SELECT_ORGANIZATION)),
  }),
  submitText: 'Next',
};

const selectCompanyErrorConfig = {
  heading: 'Company Not Found!..',
  subheading: 'Your company is not listed in Tally.',
  description: 'It seems your company hasn’t been registered in Tally yet.',
  instructionsTitle: 'To continue, please:',
  instructions: [
    'Open Tally on your system',
    'Create your company there',
    'Return here and refresh the list',
  ],
  note: 'Only companies created in Tally will be available for selection.\n\nIt won’t take long—let’s get everything ready for you.',
};
export { selectCompanyConfig, selectCompanyErrorConfig };
