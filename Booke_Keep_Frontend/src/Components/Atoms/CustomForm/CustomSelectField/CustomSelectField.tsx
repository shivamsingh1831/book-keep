import { forwardRef } from 'react';
import { FieldError } from 'react-hook-form';
import './CustomSelectField.scss';

interface CustomSelectFieldProps {
  label: string;
  name: string;
  options: string[];
  error?: FieldError;
}

const CustomSelectField = forwardRef<HTMLSelectElement, CustomSelectFieldProps>(
  ({ label, name, options, error, ...rest }, ref) => {
    return (
      <div className="select-field">
        <label htmlFor={name}>{label}</label>

        <div className="select-wrapper">
          <select id={name} name={name} ref={ref} {...rest}>
            {options.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </div>

        {error && <span className="error">{error.message}</span>}
      </div>
    );
  }
);

// ✅ Add display name for better debugging
CustomSelectField.displayName = 'CustomSelectField';

export default CustomSelectField;
