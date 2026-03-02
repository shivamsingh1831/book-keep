export const ErrorType = {
  IS_REQUIRED: 'isRequired',
  IS_REGEX_VALID: 'isRegexValid',
  NONE: 'none',
} as const;

export const ErrorMessage = {
  FIELD_REQUIRED: 'This field is required',
  DEFAULT: 'Invalid input',
};

export type ErrorTypeValue = (typeof ErrorType)[keyof typeof ErrorType];
