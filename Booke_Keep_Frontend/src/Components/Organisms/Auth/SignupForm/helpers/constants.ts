// Library
import * as yup from 'yup';

// Types
import {
  FieldConfig,
  FormConfig,
} from '../../../../Molecules/CustomForm/helpers/types';

// Constants
import { FIELD_NAMES, LABELS, REGEX } from '../../helpers/constants';
import {
  FORM_FIELDS_TYPES,
  VALIDATION_MESSAGES,
} from '../../../../../Shared/Constants';

// Utils
import { getRequiredFieldMessage } from '../../../../Molecules/CustomForm/helpers/utils';

const signupFormConfig: FormConfig = {
  title: 'Sign Up',
  fields: [
    {
      name: FIELD_NAMES.NAME,
      label: LABELS.NAME,
      type: FORM_FIELDS_TYPES.TEXT,
    },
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
    {
      name: FIELD_NAMES.CONFIRM_PASSWORD,
      label: LABELS.CONFIRM_PASSWORD,
      type: FORM_FIELDS_TYPES.PASSWORD,
    },
  ] satisfies FieldConfig[],

  schema: yup.object().shape({
    [FIELD_NAMES.NAME]: yup
      .string()
      .matches(REGEX.NAME, VALIDATION_MESSAGES.INVALID_NAME)
      .required(getRequiredFieldMessage(FIELD_NAMES.NAME)),

    [FIELD_NAMES.EMAIL]: yup
      .string()
      .matches(REGEX.EMAIL, VALIDATION_MESSAGES.INVALID_EMAIL)
      .required(getRequiredFieldMessage(FIELD_NAMES.EMAIL)),

    [FIELD_NAMES.PASSWORD]: yup
      .string()
      .matches(REGEX.STRONG_PASSWORD, VALIDATION_MESSAGES.INVALID_PASSWORD)
      .required(getRequiredFieldMessage(FIELD_NAMES.PASSWORD)),

    [FIELD_NAMES.CONFIRM_PASSWORD]: yup
      .string()
      .oneOf(
        [yup.ref(FIELD_NAMES.PASSWORD)],
        VALIDATION_MESSAGES.PASSWORD_MATCH
      )
      .required(VALIDATION_MESSAGES.CONFIRM_PASSWORD),
  }),
  submitText: 'Sign Up',
};

export { signupFormConfig };
