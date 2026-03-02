import * as yup from 'yup';

export interface FormConfig {
  title: string;
  fields: FieldConfig[];
  schema: yup.ObjectSchema<any>;
  submitText: string;
}

export interface DefaultValuesType {
  [key: string]: string;
}
export interface FieldConfig {
  name: string;
  label: string;
  type: string;
  readOnly?: boolean;
  options?: string[];
  onchange?: (event: React.ChangeEvent<HTMLInputElement>) => void;
}
