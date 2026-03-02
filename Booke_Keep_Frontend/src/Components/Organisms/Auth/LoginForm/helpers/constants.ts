// Library
import * as yup from 'yup';

// Constants
import { FIELD_NAMES, LABELS, REGEX } from '../../helpers/constants';
import { FORM_FIELDS_TYPES, VALIDATION_MESSAGES } from '../../../../../Shared/Constants';

// Types
import { FormConfig } from '../../../../Molecules/CustomForm/helpers/types';

// Utils
import { getRequiredFieldMessage } from '../../../../Molecules/CustomForm/helpers/utils';

const loginFormConfig: FormConfig = {
  title: 'Login',
  fields: [
    {
      name: FIELD_NAMES.EMAIL,
      label: LABELS.EMAIL,
      type: FORM_FIELDS_TYPES.EMAIL,
    },
    {
      name: FIELD_NAMES.PASSWORD,
      label: LABELS.PASSWORD,
      type: FORM_FIELDS_TYPES.PASSWORD,
    },
  ],
  schema: yup.object().shape({
    [FIELD_NAMES.EMAIL]: yup
      .string()
      .matches(REGEX.EMAIL, VALIDATION_MESSAGES.INVALID_EMAIL)
      .required(getRequiredFieldMessage(FIELD_NAMES.EMAIL)),

    [FIELD_NAMES.PASSWORD]: yup
      .string()
      .matches(REGEX.STRONG_PASSWORD, VALIDATION_MESSAGES.INVALID_PASSWORD)
      .required(getRequiredFieldMessage(FIELD_NAMES.PASSWORD)),
  }),
  submitText: 'Login',
};

export { loginFormConfig };
