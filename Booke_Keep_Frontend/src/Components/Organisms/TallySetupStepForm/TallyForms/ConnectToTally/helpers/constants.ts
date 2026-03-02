// Library
import * as yup from 'yup';

// Types
import { FormConfig } from '../../../../../Molecules/CustomForm/helpers/types';

// Constants
import { TALLY_FIELD_NAMES } from '../../../helpers/constants';

// Utility
import { getRequiredFieldMessage } from '../../../../../Molecules/CustomForm/helpers/utils';

const connectToTallyConfig: FormConfig = {
  title: 'Connect To Tally',
  fields: [
    {
      name: TALLY_FIELD_NAMES.TALLY_URL,
      label: 'Tally URL',
      type: 'Text',
    },
    {
      name: TALLY_FIELD_NAMES.TALLY_PORT_NO,
      label: 'Tally Port No',
      type: 'Text',
    },
  ],
  schema: yup.object().shape({
    [TALLY_FIELD_NAMES.TALLY_URL]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.TALLY_URL)),

    [TALLY_FIELD_NAMES.TALLY_PORT_NO]: yup
      .string()
      .min(6, 'Password must be at least 6 characters')
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.TALLY_PORT_NO)),
  }),
  submitText: 'Connect',
};

export { connectToTallyConfig };
