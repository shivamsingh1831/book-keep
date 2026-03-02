// Libraries
import { useState } from 'react';
import { useForm, FieldValues } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import { SingleValue } from 'react-select';

// Custom Components
import CustomButton from '../../Atoms/CustomButton';
import CustomSelectField from '../../Atoms/CustomForm/CustomSelectField';
import CustomInputField from '../../Atoms/CustomForm/CustomInputField';
import SelectCompanyName from '../../Organisms/SelectCompanyName/SelectCompanyName';

// Types
import { DefaultValuesType, FieldConfig } from './helpers/types';

// Utilities
import { getFieldError } from './helpers/utils';

// Constants
import {
  BUTTON_TEXT,
  FORM_FIELDS_TYPES,
  CONNECTION_LABEL,
  CONNECTION_STATUS,
  CONNECTION_MESSAGES,
} from '../../../Shared/Constants';
import { STATUS } from '../../../Shared/enum';

interface OptionType {
  value: string;
  label: string;
}

interface CustomFormProps {
  title?: string;
  schema: yup.ObjectSchema<any>;
  fields: FieldConfig[];
  onSubmit: (data: FieldValues) => void;
  disbaleSubmit?: boolean;
  submitBtnText?: string;
  secondaryAction?: React.ReactNode;
  additionalAction?: React.ReactNode;
  notificationMessage?: React.ReactNode;
  defaultValues?: DefaultValuesType;
  secondaryButtonText?: string;
  handleSecondaryButtonClick?: () => void;
  connectionStatus?: string | null;
  companyList?: { name: string; startingFrom?: string; guid?: string }[];
  handleCompanySelect?: (selectedOption: SingleValue<OptionType>) => void;
}

const CustomForm = ({
  title,
  schema,
  fields,
  onSubmit,
  disbaleSubmit,
  submitBtnText,
  secondaryButtonText,
  handleSecondaryButtonClick = () => {},
  secondaryAction = <></>,
  additionalAction = <></>,
  notificationMessage = <></>,
  defaultValues,
  connectionStatus,
  companyList,
  handleCompanySelect,
}: CustomFormProps) => {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: yupResolver(schema),
    defaultValues,
  });

  const [visiblePasswords, setVisiblePasswords] = useState<
    Record<string, boolean>
  >({});

  const togglePasswordVisibility = (fieldName: string) => {
    setVisiblePasswords((prev) => ({
      ...prev,
      [fieldName]: !prev[fieldName],
    }));
  };

  // Function to render the correct field component
  const renderField = (field: FieldConfig) => {
    const registered = register(field.name);

    const mergedOnChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      registered.onChange(e);
      field.onchange?.(e);
    };
    if (field.type === FORM_FIELDS_TYPES.SELECT) {
      return (
        <CustomSelectField
          key={field.name}
          label={field.label}
          options={field.options || []} // Pass the options to CustomSelectField
          error={getFieldError(errors[field.name])}
          {...register(field.name)}
        />
      );
    }

    return (
      <CustomInputField
        key={field.name}
        label={field.label}
        error={getFieldError(errors[field.name])}
        showToggle={field.type === FORM_FIELDS_TYPES.PASSWORD}
        isVisible={!!visiblePasswords[field.name]}
        onToggle={() => togglePasswordVisibility(field.name)}
        {...register(field.name)} // spread first!
        type={
          field.type === FORM_FIELDS_TYPES.PASSWORD &&
          visiblePasswords[field.name]
            ? FORM_FIELDS_TYPES.TEXT
            : field.type
        }
        defaultValue={defaultValues?.[field.name]}
        readOnly={field?.readOnly}
        {...registered}
        onChange={mergedOnChange}
      />
    );
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      {title && <h2 className="form-title">{title}</h2>}
      {fields.map(renderField)}
      {notificationMessage ? <div>{notificationMessage}</div> : null}
      <div className="form-actions">
        {additionalAction ? (
          <div className="form-additional-action">{additionalAction}</div>
        ) : null}
        {secondaryAction ? (
          <div className="form-secondary-action">{secondaryAction}</div>
        ) : null}
      </div>
      {secondaryButtonText ? (
        <div className="custom-button mb-2">
          <CustomButton
            type="button"
            className="wide-btn"
            onClick={handleSecondaryButtonClick}
          >
            {secondaryButtonText}
          </CustomButton>
        </div>
      ) : null}

      {connectionStatus === STATUS.success && (
        <div className="company-list">
          <SelectCompanyName
            companyList={companyList}
            onChange={handleCompanySelect}
          />
        </div>
      )}
      {connectionStatus && (
        <div className={`connection-error ${connectionStatus}`}>
          <p>{CONNECTION_LABEL.TALLY}</p>
          <p>
            {connectionStatus === CONNECTION_STATUS.ERROR
              ? CONNECTION_MESSAGES.FAILED
              : CONNECTION_MESSAGES.SUCCESS}
          </p>
        </div>
      )}
      <div className="custom-button">
        <CustomButton
          type="submit"
          className="wide-btn"
          disabled={disbaleSubmit}
        >
          {submitBtnText ?? BUTTON_TEXT.SUBMIT}
        </CustomButton>
      </div>
    </form>
  );
};

export default CustomForm;
