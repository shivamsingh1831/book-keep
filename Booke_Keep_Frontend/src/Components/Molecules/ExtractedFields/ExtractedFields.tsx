import { useCallback, useMemo, useState } from 'react';
import { useSelector } from 'react-redux';
import useNotification from '../../../Hooks/useNotification';
import {
  CommonErrorResponse,
  DynamicField,
  DynamicFieldArrayItem,
  ExtractedData,
  FieldValue,
} from '../../../Services/Api/Constants';
import { useOnApproveMutation } from '../../../Services/Api/module/fileApi';
import { MESSAGES, ValidFieldFlags } from '../../../Shared/Constants';
import { STATUS } from '../../../Shared/enum';
import {
  areAllFieldsApproved,
  formatCamelCase,
} from '../../../Shared/functions';
import ExtractedField from '../../Atoms/ExtractedField';
import RetryButton from '../../Atoms/RetryButton';
import TextLoader from '../../Atoms/TextLoader';
import FieldWrapper from '../../Cells/FieldWrapper';
import ItemTable from '../SpreadSheet/ItemSheet';
import AmountTable from '../SpreadSheet/AmountSheet';
import {
  getUpdatedItemField,
  getUpdatedTaxFields,
} from '../SpreadSheet/helper/utils';

type ExtractedFieldsProps = {
  setData: React.Dispatch<React.SetStateAction<ExtractedData | null>>;
  data: ExtractedData | null;
  oldStateRef: React.MutableRefObject<ExtractedData | null>;
  loading: boolean;
  invoiceId: string;
  setIsSubmitDisable: React.Dispatch<React.SetStateAction<boolean>>;
  setIsValidFieldsFlag: React.Dispatch<React.SetStateAction<ValidFieldFlags>>;
  error?: boolean;
  onRetry?: () => void;
};

const ExtractedFields: React.FC<ExtractedFieldsProps> = ({
  setData,
  data,
  oldStateRef,
  loading,
  error = true,
  setIsSubmitDisable,
  setIsValidFieldsFlag,
  onRetry = () => {},
  invoiceId,
}) => {
  const notify = useNotification();
  const [fieldKeyToApprove, setFieldKeyToApprove] = useState<string | null>(
    null
  );
  const [onApprove] = useOnApproveMutation();
  const companyName = useSelector((state: any) => state.common.companyName);
  const [totalAmount, setTotalAmount] = useState<number>(0);
  const [total, setTotal] = useState<number>(0);

  const extractFieldValues = (field: unknown): FieldValue | undefined => {
    if (
      typeof field === 'object' &&
      field !== null &&
      'value' in field &&
      'confidenceScore' in field &&
      'approved' in field
    ) {
      const casted = field as FieldValue;

      return {
        value: casted.value,
        confidenceScore: casted.confidenceScore,
        approved: casted.approved,
      };
    }

    return undefined;
  };

  const handleArrayFieldChange = useCallback(
    (arrParentKey: string, id: number, fieldKey: string, newValue: string) => {
      if (!data) return;
      setData((prevData): ExtractedData | null => {
        if (!prevData) return prevData;

        const arrayItems = prevData[arrParentKey] as DynamicFieldArrayItem[];
        const prevArrayItems = oldStateRef.current?.[
          arrParentKey
        ] as DynamicFieldArrayItem[];
        const index = arrayItems?.findIndex((item) => item.id === id);
        if (index === -1) return prevData;

        const targetItem = arrayItems[index];
        const prevItem = prevArrayItems?.[index];
        const oldValues = extractFieldValues(
          prevItem?.[fieldKey] as DynamicField
        );
        const oldValue = oldValues?.value;
        const fieldObj = targetItem[fieldKey] as FieldValue;
        if (oldValues?.approved) {
          setIsSubmitDisable(newValue === oldValue);
        }

        let approve = false;
        if (oldValues?.approved) {
          approve =
            newValue === oldValue || newValue === Number(oldValue).toFixed(2);
        }

        const updatedItem: DynamicFieldArrayItem = {
          ...targetItem,
          [fieldKey]: {
            ...fieldObj,
            value: newValue,
            approved: approve,
          },
        };

        const updatedArray = [...arrayItems];
        updatedArray[index] = updatedItem;
        console.log('updatedArray', updatedArray);
        const { updatedFields, totalTax } = getUpdatedItemField(
          updatedArray,
          prevArrayItems
        );
        console.log('updatedFields', updatedFields);
        const updatedState = {
          ...prevData,

          [arrParentKey]: updatedFields,
          taxDetails: getUpdatedTaxFields(
            prevData.taxDetails,
            totalTax ?? {
              cgstAmount: 0,
              sgstAmount: 0,
              igstAmount: 0,
              vatAmount: 0,
              totalAmount: 0,
            }
          ),
        };
        if (areAllFieldsApproved(updatedState as ExtractedData)) {
          setIsSubmitDisable(true);
        } else {
          setIsSubmitDisable(false);
        }
        return updatedState as ExtractedData;
      });
    },
    [data, oldStateRef, setData, setIsSubmitDisable]
  );

  const handleObjectFieldChange = useCallback(
    (sectionKey: string, fieldKey: string, newValue: string) => {
      const oldField = (oldStateRef.current?.[sectionKey] as ExtractedData)?.[
        fieldKey
      ];
      const oldValues = extractFieldValues(oldField);
      const oldValue = oldValues?.value;
      setData((prevData) => {
        if (!prevData) return prevData;

        const currentSection = prevData[sectionKey];
        const currentField = (currentSection as ExtractedData)?.[
          fieldKey
        ] as FieldValue;

        if (oldValues?.approved) {
          setIsSubmitDisable(newValue === oldValue);
        }

        let approve = false;
        if (oldValues?.approved) {
          approve = newValue === oldValue;
        }

        const updatedState = {
          ...prevData,
          [sectionKey]: {
            ...currentSection,
            [fieldKey]: {
              ...currentField,
              value: newValue,
              approved: approve,
            },
          } as DynamicField,
        };
        if (areAllFieldsApproved(updatedState)) {
          setIsSubmitDisable(true);
        } else {
          setIsSubmitDisable(false);
        }
        return updatedState;
      });
    },
    [oldStateRef, setData, setIsSubmitDisable]
  );

  const handleChange = useCallback(
    (
      sectionKey: string,
      fieldKey: string,
      newValue: string,
      arrParentKey?: string,
      id?: number
    ) => {
      if (!data) return;
      if (arrParentKey && id !== undefined) {
        handleArrayFieldChange(arrParentKey, id, fieldKey, newValue);
      } else {
        handleObjectFieldChange(sectionKey, fieldKey, newValue);
      }
    },
    [data, handleArrayFieldChange, handleObjectFieldChange]
  );

  const updateArrayFieldOnApprove = useCallback(
    (
      arrParentKey: string,
      id: number,
      fieldKey: string,
      newValue: string,
      approvedValue: boolean
    ) => {
      if (!data) return;
      if (oldStateRef.current) {
        const oldRefState = oldStateRef.current;
        const arrayItems = oldRefState[arrParentKey] as DynamicFieldArrayItem[];
        const index = arrayItems.findIndex((item) => item.id === id);
        if (index === -1) return;
        const targetItem = arrayItems[index];
        const fieldObj = targetItem[fieldKey] as FieldValue;
        const updatedItem: DynamicFieldArrayItem = {
          ...targetItem,
          [fieldKey]: {
            ...fieldObj,
            approved: approvedValue,
            value: newValue,
          },
        };
        const updatedArray = [...arrayItems];
        updatedArray[index] = updatedItem;

        oldStateRef.current[arrParentKey] = updatedArray;
      }
      setData((prevData) => {
        if (!prevData) return prevData;

        const arrayItems = prevData[arrParentKey] as DynamicFieldArrayItem[];

        const index = arrayItems?.findIndex((item) => item.id === id);
        if (index === -1) return prevData;

        const targetItem = arrayItems[index];
        const fieldObj = targetItem[fieldKey] as FieldValue;

        const updatedItem: DynamicFieldArrayItem = {
          ...targetItem,
          [fieldKey]: {
            ...fieldObj,
            approved: true,
            confidenceScore: 1,
          },
        };

        const updatedArray = [...arrayItems];
        updatedArray[index] = updatedItem;

        return {
          ...prevData,
          [arrParentKey]: updatedArray,
        };
      });
    },
    [data, oldStateRef, setData]
  );
  const updateObjectFieldOnApprove = useCallback(
    (
      sectionKey: string,
      fieldKey: string,
      newValue: string,
      approvedValue: boolean
    ) => {
      if (oldStateRef.current) {
        const oldRefState = oldStateRef.current;
        const oldRefCurrentSection = oldRefState[sectionKey];
        (
          (oldRefCurrentSection as ExtractedData)[fieldKey] as FieldValue
        ).approved = approvedValue;
        (
          (oldRefCurrentSection as ExtractedData)[fieldKey] as FieldValue
        ).value = newValue;
      }
      setData((prevData) => {
        if (!prevData) return prevData;

        const currentSection = prevData[sectionKey];
        const currentField = (currentSection as ExtractedData)?.[fieldKey];

        return {
          ...prevData,
          [sectionKey]: {
            ...currentSection,
            [fieldKey]: {
              ...currentField,
              value: newValue,
              approved: true,
              confidenceScore: 1,
            },
          } as DynamicField,
        };
      });
    },
    [oldStateRef, setData]
  );
  const handleOnApprove = useCallback(
    async (
      sectionKey: string,
      fieldKey: string,
      newFieldValue: string,
      approvedValue: boolean,
      arrParentKey?: string,
      id?: number,
      approvalForAll?: boolean
    ) => {
      try {
        let successMessage = MESSAGES.NOTIFICATION.APPROVED;
        if (id === undefined) {
          const response = await onApprove({
            category: sectionKey,
            title: fieldKey,
            value: newFieldValue,
            invoiceId,
            itemId: null,
            companyName,
            approvedForAll: approvalForAll ?? false,
          }).unwrap();
          successMessage = response?.message || successMessage;
          updateObjectFieldOnApprove(
            sectionKey,
            fieldKey,
            newFieldValue,
            approvedValue
          );
        } else {
          const response = await onApprove({
            category: arrParentKey?.toString() ?? sectionKey,
            title: fieldKey,
            value: newFieldValue,
            invoiceId,
            itemId: id.toString(),
            companyName,
            approvedForAll: approvalForAll ?? false,
          }).unwrap();
          successMessage = response?.message || successMessage;
          updateArrayFieldOnApprove(
            arrParentKey?.toString() ?? sectionKey,
            id,
            fieldKey,
            newFieldValue,
            approvedValue
          );
        }
        setFieldKeyToApprove(null);
        notify(successMessage);
      } catch (catchError) {
        setFieldKeyToApprove(null);
        const errorObj = catchError as CommonErrorResponse;
        const errorMessage =
          errorObj?.data?.message || MESSAGES.NOTIFICATION.REJECTED;
        notify(errorMessage, { type: STATUS.error });
      }
    },
    [
      companyName,
      invoiceId,
      notify,
      onApprove,
      updateArrayFieldOnApprove,
      updateObjectFieldOnApprove,
    ]
  );

  const onApproveClickHandler = useCallback(
    (
      sectionKey: string,
      fieldKey: string,
      newFieldValue: string,
      approvedValue: any,
      isValid: boolean,
      arrParentKey?: string,
      id?: number
    ) => {
      setIsValidFieldsFlag((prev) => ({
        ...prev,
        [`${sectionKey}_${formatCamelCase(fieldKey)}`]: isValid,
      }));

      handleOnApprove(
        sectionKey,
        fieldKey,
        newFieldValue,
        approvedValue,
        arrParentKey,
        id
      );
    },
    [handleOnApprove, setIsValidFieldsFlag]
  );

  const renderFields = useCallback(
    (
      sectionKey: string,
      fields: DynamicField | DynamicFieldArrayItem,
      id?: number,
      arrParentKey?: string | undefined
    ) => {
      return (
        <FieldWrapper
          key={sectionKey}
          title={formatCamelCase(sectionKey)}
          id={id}
        >
          {sectionKey === 'items' && (
            <ItemTable
              key={invoiceId}
              fields={fields}
              totalAmount={totalAmount}
              total={total}
              setTotal={setTotal}
              setTotalAmount={setTotalAmount}
              onChange={(newValue: string, fieldKey: string, id) => {
                handleChange(sectionKey, fieldKey, newValue, sectionKey, id);
              }}
              onApproveClick={(
                approvedValue,
                newFieldValue,
                isValid,
                fieldKey,
                id
              ) =>
                onApproveClickHandler(
                  sectionKey,
                  fieldKey,
                  newFieldValue,
                  approvedValue,
                  isValid,
                  sectionKey,
                  id
                )
              }
              setIsValidFieldsFlag={setIsValidFieldsFlag}
            />
          )}
          {sectionKey !== 'items' && sectionKey === 'taxDetails' && (
            <AmountTable
              key={invoiceId}
              invoiceId={invoiceId}
              fields={fields}
              totalAmount={totalAmount}
              total={total}
              // onChange={(newValue: string, fieldKey: string) => {
              //   handleChange(sectionKey, fieldKey, newValue, sectionKey, id);
              // }}
            />
          )}

          {sectionKey !== 'items' &&
            Array.isArray(fields) &&
            fields.map((nestedField, i) =>
              renderFields(
                `Item ${i + 1}`,
                nestedField,
                nestedField?.id,
                sectionKey
              )
            )}

          {sectionKey !== 'items' &&
            sectionKey !== 'taxDetails' &&
            !Array.isArray(fields) &&
            Object.entries(fields || {}).map(([fieldKey, fieldValue]) => {
              const isFieldObject = typeof fieldValue === 'object';
              if (!isFieldObject) return null;

              const isApproved = fieldValue?.approved;
              const disableApprove = isApproved;
              const buttonText = isApproved
                ? MESSAGES.NOTIFICATION.APPROVED
                : MESSAGES.NOTIFICATION.APPROVE;

              return (
                <ExtractedField
                  key={fieldKey}
                  sectionKey={sectionKey}
                  title={formatCamelCase(fieldKey)}
                  placeholder={`Enter ${formatCamelCase(fieldKey)}`}
                  value={fieldValue?.value || ''}
                  confidenceScore={fieldValue?.confidenceScore}
                  onChange={(newValue: string) => {
                    handleChange(
                      sectionKey,
                      fieldKey,
                      newValue,
                      arrParentKey,
                      id
                    );
                  }}
                  onApproveClick={(approvedValue, newFieldValue, isValid) =>
                    onApproveClickHandler(
                      sectionKey,
                      fieldKey,
                      newFieldValue,
                      approvedValue,
                      isValid,
                      arrParentKey,
                      id
                    )
                  }
                  disableApprove={disableApprove}
                  approveButtonText={buttonText}
                  approveButtonLoading={
                    fieldKeyToApprove === `${fieldKey}_${fieldValue?.value}`
                  }
                  regex={fieldValue?.regex}
                  isRequired={fieldValue?.required}
                  regexMessage={fieldValue?.regexMessage}
                  setIsValidFieldsFlag={setIsValidFieldsFlag}
                />
              );
            })}
        </FieldWrapper>
      );
    },
    [
      fieldKeyToApprove,
      handleChange,
      invoiceId,
      onApproveClickHandler,
      setIsValidFieldsFlag,
      total,
      totalAmount,
    ]
  );

  const extractedData = useMemo(() => {
    if (!data) return null;
    return Object.entries(data || {}).map(([sectionKey, fields]) =>
      renderFields(sectionKey, fields)
    );
  }, [data, renderFields]);

  if (error)
    return (
      <div className="retrybtn-data">
        {' '}
        <RetryButton onClick={onRetry} />
      </div>
    );

  if (loading && !fieldKeyToApprove) return <TextLoader />;

  return <div className="extracted-data">{extractedData}</div>;
};

export default ExtractedFields;
