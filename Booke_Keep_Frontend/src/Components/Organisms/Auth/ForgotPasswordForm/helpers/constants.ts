// Libraries
import * as yup from 'yup';

// Constants
import { FIELD_NAMES, LABELS, REGEX } from '../../helpers/constants';
import { FORM_FIELDS_TYPES } from '../../../../../Shared/Constants';

// Utils
import { getRequiredFieldMessage } from '../../../../Molecules/CustomForm/helpers/utils';

// Types
import { FormConfig } from '../../../../Molecules/CustomForm/helpers/types';

const forgotPasswordFormConfig: FormConfig = {
  title: 'Forgot Password',
  fields: [
    {
      name: FIELD_NAMES.EMAIL,
      label: LABELS.EMAIL,
      type: FORM_FIELDS_TYPES.EMAIL,
    },
  ],
  schema: yup.object().shape({
    [FIELD_NAMES.EMAIL]: yup
      .string()
      .matches(REGEX.EMAIL, 'Invalid email')
      .required(getRequiredFieldMessage(FIELD_NAMES.EMAIL)),
  }),
  submitText: 'Submit',
};

export { forgotPasswordFormConfig };
