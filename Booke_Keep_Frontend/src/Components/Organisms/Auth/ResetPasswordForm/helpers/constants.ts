// Library
import * as yup from 'yup';

// Constants
import { FIELD_NAMES, LABELS, REGEX } from '../../helpers/constants';
import {
  FORM_FIELDS_TYPES,
  VALIDATION_MESSAGES,
} from '../../../../../Shared/Constants';

// Types
import { FormConfig } from '../../../../Molecules/CustomForm/helpers/types';

// Utils
import { getRequiredFieldMessage } from '../../../../Molecules/CustomForm/helpers/utils';

const resetPasswordFormConfig: FormConfig = {
  title: 'Reset Password',
  fields: [
    {
      name: FIELD_NAMES.NEW_PASSWORD,
      label: LABELS.NEW_PASSWORD,
      type: FORM_FIELDS_TYPES.PASSWORD,
    },
    {
      name: FIELD_NAMES.CONFIRM_PASSWORD,
      label: LABELS.CONFIRM_PASSWORD,
      type: FORM_FIELDS_TYPES.PASSWORD,
    },
  ],
  schema: yup.object().shape({
    [FIELD_NAMES.NEW_PASSWORD]: yup
      .string()
      .matches(REGEX.STRONG_PASSWORD, VALIDATION_MESSAGES.INVALID_PASSWORD)
      .required(getRequiredFieldMessage(FIELD_NAMES.NEW_PASSWORD)),

    [FIELD_NAMES.CONFIRM_PASSWORD]: yup
      .string()
      .oneOf(
        [yup.ref(FIELD_NAMES.NEW_PASSWORD)],
        VALIDATION_MESSAGES.PASSWORD_MATCH
      )
      .required(VALIDATION_MESSAGES.CONFIRM_PASSWORD),
  }),
  submitText: 'Reset',
};

export { resetPasswordFormConfig };
