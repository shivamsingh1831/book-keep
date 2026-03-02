import React, {
  HTMLInputTypeAttribute,
  useCallback,
  useEffect,
  useMemo,
  useState,
} from 'react';

import {
  CLASS_NAMES,
  CONFIDENCE_CONFIG,
  ValidFieldFlags,
  MESSAGES,
} from '../../../Shared/Constants';
import { ErrorMessage, ErrorType, ErrorTypeValue } from './helpers/constants';
import CommonModal from '../../Molecules/CommonModal';
import {
  changeValueType,
  formatCamelCase,
  regexValidation,
  replaceToLowerCase,
} from '../../../Shared/functions';

import IMAGES from '../../../Shared/Images';
import './ExtractedField.scss';

type ExtractedFieldProps = {
  title: string;
  sectionKey: string;
  onApproveClick: (
    approvedValue: any,
    newFieldValue: any,
    isValid: any,
    approvalForAll: boolean
  ) => void;
  confidenceScore: number;
  disableApprove: boolean;
  approveButtonLoading: boolean;
  setIsValidFieldsFlag: React.Dispatch<React.SetStateAction<ValidFieldFlags>>;
  isRequired?: boolean;
  regex?: RegExp;
  placeholder?: string;
  value?: HTMLInputTypeAttribute;
  onChange?: (e: string) => void;
  id?: string;
  approveButtonText?: string;
  regexMessage?: string;
};

const ExtractedField: React.FC<ExtractedFieldProps> = ({
  title,
  sectionKey,
  confidenceScore,
  onApproveClick,
  disableApprove,
  isRequired,
  regex,
  placeholder = 'placeholder',
  value = 'dummy',
  onChange = () => {},
  id = `input-${replaceToLowerCase(title)}`,
  approveButtonText = 'Save',
  approveButtonLoading,
  regexMessage,
  setIsValidFieldsFlag,
}) => {
  const [errorType, setErrorType] = useState<ErrorTypeValue>(ErrorType.NONE);
  const [showModal, setShowModal] = useState(false);

  const borderColor = useMemo(() => {
    if (!value) {
      return CLASS_NAMES.SCORE_NULL;
    }
    if (confidenceScore < CONFIDENCE_CONFIG.DANGER) {
      return CLASS_NAMES.SCORE_RED;
    }
    if (confidenceScore < CONFIDENCE_CONFIG.WARNING) {
      return CLASS_NAMES.SCORE_YELLOW;
    }
    return CLASS_NAMES.SCORE_GREEN;
  }, [confidenceScore, value]);
  const handleOnApprove = () => {
    const isEmailField =
      title.toLowerCase().includes('email') ||
      sectionKey.toLowerCase().includes('email');

    if (isEmailField) {
      setShowModal(true);
    } else {
      onApproveClick(true, value, true, false);
    }
  };
  const confidenceScoreText = useCallback((newConfidenceScore: number) => {
    return Math.round(
      newConfidenceScore * CONFIDENCE_CONFIG.CONFIDENCE_MULTIPLIER
    );
  }, []);
  const isEmpty = (val: any) => {
    if (typeof val === 'string') return val.trim().length === 0;
    if (typeof val === 'number') return false; // numbers are never "empty"
    return !val; // handles null, undefined, etc.
  };

  const setFieldsFlag = useCallback(
    (fieldValue: string) => {
      let isValid = true;
      if (isRequired && isEmpty(fieldValue)) {
        setErrorType(ErrorType.IS_REQUIRED);
        setIsValidFieldsFlag((prev) => ({
          ...prev,
          [`${sectionKey}_${title}`]: false,
        }));

        return;
      }
      if (regex) {
        const regexObj = new RegExp(regex);
        isValid = regexValidation(regexObj, fieldValue);
        setErrorType(isValid ? ErrorType.NONE : ErrorType.IS_REGEX_VALID);
      } else {
        setErrorType(ErrorType.NONE);
      }
      setIsValidFieldsFlag((prev) => ({
        ...prev,
        [`${sectionKey}_${title}`]: isValid,
      }));
    },
    [isRequired, regex, sectionKey, setIsValidFieldsFlag, title]
  );

  const onChangeHandler = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFieldsFlag(e.target.value);
    onChange(changeValueType(e.target.value));
  };

  const errorMessage = (error: ErrorTypeValue) => {
    switch (error) {
      case ErrorType.IS_REQUIRED:
        return ErrorMessage.FIELD_REQUIRED;
      case ErrorType.IS_REGEX_VALID:
        return regexMessage ?? ErrorMessage.DEFAULT;
      default:
        return ErrorMessage.DEFAULT;
    }
  };

  const handleModalOk = async () => {
    onApproveClick(true, value, true, true);
    setShowModal(false);
  };

  const handleModalClose = () => {
    setShowModal(false);
    if (value) onApproveClick(true, value, true, false);
  };

  useEffect(() => {
    setFieldsFlag(value);
  }, [setFieldsFlag, value]);
  return (
    <div
      className={`extracted-field ${title === 'Address' ? 'address-field' : ''} ${errorType !== ErrorType.NONE ? 'field-error' : ''}`}
    >
      <label className="extracted-field__title" htmlFor={id}>
        {formatCamelCase(title)}
      </label>
      <div className="d-flex gap-2">
        <div className="form-group flex-1">
          <input
            id={id}
            type="text"
            placeholder={placeholder}
            value={value}
            onChange={onChangeHandler}
            onFocus={(e) => setFieldsFlag(e.target.value)}
            onBlur={(e) => setFieldsFlag(e.target.value)}
            className={`extracted-field__input ${borderColor}`}
          />
          <span className="scoreField">
            {value && confidenceScoreText(confidenceScore)}
          </span>
        </div>

        {approveButtonLoading ? (
          <div className="input-loader">
            <div className="d-flex align-items-center justify-content-center px-3">
              <div className="spinner-border text-success" aria-hidden="true" />
              <span className="visually-hidden">Loading...</span>
            </div>
          </div>
        ) : (
          <button
            className="extracted-field__approve-btn"
            type="button"
            onClick={handleOnApprove}
            disabled={disableApprove || !value || errorType !== ErrorType.NONE}
          >
            <span>
              <img src={IMAGES.tickIcon} alt="Approve" />
            </span>
            {approveButtonText}
          </button>
        )}
      </div>
      {errorType !== ErrorType.NONE && (
        <div className="error-msg">{errorMessage(errorType)}</div>
      )}
      <CommonModal
        isOpen={showModal}
        onRequestClose={handleModalClose}
        onOk={handleModalOk}
        message={MESSAGES.NOTIFICATION.SAVE_EMAIL}
        okText={MESSAGES.NOTIFICATION.YES}
        closeText={MESSAGES.NOTIFICATION.NO}
      />
    </div>
  );
};

export default ExtractedField;
