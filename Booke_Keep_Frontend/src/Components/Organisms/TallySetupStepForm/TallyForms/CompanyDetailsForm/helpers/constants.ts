import * as yup from 'yup';
import { FormConfig } from '../../../../../Molecules/CustomForm/helpers/types';
import { getRequiredFieldMessage } from '../../../../../Molecules/CustomForm/helpers/utils';
import {
  TALLY_FIELD_NAMES,
  TALLY_FIELDS_LABELS,
} from '../../../helpers/constants';

const companyDetailsConfig: FormConfig = {
  title: 'Company Details',
  fields: [
    {
      name: TALLY_FIELD_NAMES.COMPANY_NAME,
      label: TALLY_FIELDS_LABELS.COMPANY_NAME,
      type: 'Text',
      readOnly: true,
    },
    {
      name: TALLY_FIELD_NAMES.ADDRESS,
      label: TALLY_FIELDS_LABELS.ADDRESS,
      type: 'Text',
      readOnly: true,
    },
    {
      name: TALLY_FIELD_NAMES.CITY,
      label: TALLY_FIELDS_LABELS.CITY,
      type: 'Text',
      readOnly: true,
    },
    {
      name: TALLY_FIELD_NAMES.STATE,
      label: TALLY_FIELDS_LABELS.STATE,
      type: 'Text',
      readOnly: true,
    },
    {
      name: TALLY_FIELD_NAMES.ZIP,
      label: TALLY_FIELDS_LABELS.ZIP,
      type: 'Text',
      readOnly: true,
    },
    {
      name: TALLY_FIELD_NAMES.PHONE,
      label: TALLY_FIELDS_LABELS.PHONE,
      type: 'Text',
      readOnly: true,
    },
    {
      name: TALLY_FIELD_NAMES.FAX,
      label: TALLY_FIELDS_LABELS.FAX,
      type: 'Text',
      readOnly: true,
    },
    {
      name: TALLY_FIELD_NAMES.EMAIL,
      label: TALLY_FIELDS_LABELS.EMAIL,
      type: 'Text',
      readOnly: true,
    },
  ],
  schema: yup.object().shape({
    [TALLY_FIELD_NAMES.COMPANY_NAME]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.COMPANY_NAME)),
    [TALLY_FIELD_NAMES.ADDRESS]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.ADDRESS)),
    [TALLY_FIELD_NAMES.CITY]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.CITY)),
    [TALLY_FIELD_NAMES.STATE]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.STATE)),
    [TALLY_FIELD_NAMES.ZIP]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.ZIP)),
    [TALLY_FIELD_NAMES.PHONE]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.PHONE)),
    [TALLY_FIELD_NAMES.FAX]: yup
      .string()
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.FAX)),
    [TALLY_FIELD_NAMES.EMAIL]: yup
      .string()
      .email('Invalid email format')
      .required(getRequiredFieldMessage(TALLY_FIELD_NAMES.EMAIL)),
  }),
  submitText: 'Review & Finish',
};

const dummyData = {
  [TALLY_FIELD_NAMES.COMPANY_NAME]: 'ABC',
  [TALLY_FIELD_NAMES.ADDRESS]: '123 Main St',
  [TALLY_FIELD_NAMES.CITY]: 'Anytown',
  [TALLY_FIELD_NAMES.STATE]: 'CA',
  [TALLY_FIELD_NAMES.ZIP]: '12345',
  [TALLY_FIELD_NAMES.PHONE]: '555-555-5555',
  [TALLY_FIELD_NAMES.FAX]: '555-555-5555',
  [TALLY_FIELD_NAMES.EMAIL]: 'abc@abc.com',
};
export { companyDetailsConfig, dummyData };

