import { forwardRef, InputHTMLAttributes } from 'react';
import { FieldError } from 'react-hook-form';
import { Eye, EyeOff } from 'lucide-react';

import { ICON_SIZE } from './helpers/constants';
import { BUTTON } from '../../../../Shared/Constants';

import './CustomInputField.scss';

interface CustomInputFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  name: string;
  error?: FieldError;
  showToggle?: boolean;
  isVisible?: boolean;
  defaultValue?: string;
  readonly?: boolean;
  onToggle?: () => void;
}

const CustomInputField = forwardRef<HTMLInputElement, CustomInputFieldProps>(
  (
    {
      label,
      name,
      error,
      showToggle,
      isVisible,
      onToggle,
      type,
      defaultValue,
      readonly,
      ...rest
    },
    ref
  ) => {
    return (
      <div className="input-field">
        <label htmlFor={name}>{label}</label>

        <div className="input-wrapper">
          <input
            id={name}
            name={name}
            ref={ref}
            type={type}
            step={'any'}
            {...rest}
            {...(defaultValue !== undefined ? { defaultValue } : {})}
            {...(readonly ? { readOnly: true } : {})}
          />

          {showToggle && (
            <button
              type={BUTTON.BUTTON_TYPE.button}
              onClick={onToggle}
              className="toggle-visibility"
              aria-label="Toggle password visibility"
            >
              {isVisible ? (
                <EyeOff size={ICON_SIZE.MEDIUM} />
              ) : (
                <Eye size={ICON_SIZE.MEDIUM} />
              )}
            </button>
          )}
        </div>

        {error && <span className="error">{error.message}</span>}
      </div>
    );
  }
);

CustomInputField.displayName = 'CustomInputField';

export default CustomInputField;
