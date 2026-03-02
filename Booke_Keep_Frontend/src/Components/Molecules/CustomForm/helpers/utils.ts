import { FieldError } from 'react-hook-form';
import { firstLetterUpperCase } from '../../../../Shared/functions';

export const getFieldError = (error: any): FieldError | undefined => {
  return error && 'message' in error ? (error as FieldError) : undefined;
};

export const getRequiredFieldMessage = (fieldName: string) => {
  return `${firstLetterUpperCase(fieldName)} is required`;
};
