import { ToWords } from 'to-words';

// Constants
import {
  DynamicField,
  DynamicFieldArrayItem,
  ExtractedData,
  FieldValue,
} from '../Services/Api/Constants';
import { FILE_TYPES, ValidFieldFlags } from './Constants';
import info from './currencyInfo.json';

const CURRENCY_INFO: Record<string, { localeCode: string; major: string; minor: string }> = info.CURRENCY_INFO;

export const firstLetterUpperCase = (message: string) => {
  if (message && message.length > 0) {
    return (
      message[0].toUpperCase() +
      message.substring(1, message.length).toLowerCase()
    );
  }
  return '';
};

export const isValidFileType = (newFile: File) =>
  newFile.type.startsWith('image/') || newFile.type === 'application/pdf';

export const formatCamelCase = (text: string): string => {
  return text
    .replace(/([A-Z])/g, ' $1') // insert space before capital letters
    .replace(/^./, (str) => str.toUpperCase()); // capitalize the first letter
};

export const areAllFieldsApproved = (data: ExtractedData): boolean => {
  const checkApproval = (value: DynamicField | FieldValue): boolean => {
    if (Array.isArray(value)) {
      return value.every((item) =>
        Object.entries(item).every(([_, nested]) => {
          if (typeof nested === 'number') return true;
          return checkApproval(nested);
        })
      );
    }

    if (
      typeof value === 'object' &&
      value !== null &&
      'value' in value &&
      'approved' in value
    ) {
      const field = value as FieldValue;
      const isEmpty = field.value === null || field.value === '';
      return field.approved || isEmpty;
    }

    if (typeof value === 'object' && value !== null) {
      return Object.values(value).every((nested) => checkApproval(nested));
    }

    return true;
  };

  return Object.values(data).every((section) =>
    Object.values(section).every((field) => checkApproval(field))
  );
};
export const approveAllFields = (data: ExtractedData): ExtractedData => {
  const approveField = (
    value: DynamicField | FieldValue
  ): DynamicField | FieldValue => {
    if (Array.isArray(value)) {
      return value.map((item) => {
        const updatedItem: DynamicFieldArrayItem = { ...item };
        Object.entries(item).forEach(([key, nested]) => {
          if (typeof nested !== 'number') {
            updatedItem[key] = approveField(nested);
          }
        });
        return updatedItem;
      });
    }

    if (
      typeof value === 'object' &&
      value !== null &&
      'value' in value &&
      'approved' in value &&
      'confidenceScore' in value
    ) {
      const field = value as FieldValue;
      const isEmpty = field.value === null || field.value === '';
      return {
        ...field,
        approved: !isEmpty,
        confidenceScore: !isEmpty ? 1 : field.confidenceScore,
      };
    }

    if (typeof value === 'object' && value !== null) {
      const updatedSection: { [key: string]: DynamicField | FieldValue } = {};
      Object.entries(value).forEach(([key, nested]) => {
        updatedSection[key] = approveField(nested);
      });
      return updatedSection as DynamicField;
    }

    return value;
  };

  const updatedData: ExtractedData = {};

  Object.entries(data).forEach(([sectionKey, section]) => {
    if (Array.isArray(section)) {
      updatedData[sectionKey] = approveField(section);
    } else {
      const updatedSection: { [key: string]: DynamicField | FieldValue } = {};
      Object.entries(section).forEach(([fieldKey, fieldValue]) => {
        updatedSection[fieldKey] = approveField(fieldValue);
      });
      updatedData[sectionKey] = updatedSection;
    }
  });

  return updatedData;
};

export const replaceToLowerCase = (text: string): string => {
  return text.replace(/\s+/g, '-').toLowerCase();
};

export const checkFileType = (file: File) => {
  if (file.type.startsWith('image/')) {
    return FILE_TYPES.IMAGE;
  }
  return FILE_TYPES.PDF;
};

export const formatCurrency = (currency: string, amount: number): string =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: currency.toUpperCase(),
    maximumFractionDigits: 0,
  }).format(amount);

export const regexValidation = (regex: RegExp, value: string): boolean => {
  if (regex) {
    return regex.test(value);
  }
  return true;
};

export const checkAllFieldsValid = (fields: ValidFieldFlags): boolean => {
  return Object.values(fields).every((field) => field);
};

export const changeValueType = (value: string): string => {
  return value;
};

export const amountToWordsByCurrency = (
  amount: number,
  currencyCode: string
): string => {
  const currencyInfo = CURRENCY_INFO[currencyCode.toUpperCase()] ?? {
    localeCode: 'en-US',
    major: 'Units',
    minor: 'Subunits',
  };

  const toWords = new ToWords({
    localeCode: currencyInfo.localeCode,
  });

  const [integerPart, decimalPartRaw] = amount.toFixed(2).split('.');
  const decimalPart = Number(decimalPartRaw);

  const majorWords = toWords.convert(Number(integerPart));
  const minorWords =
    decimalPart > 0
      ? ` and ${toWords.convert(decimalPart)} ${currencyInfo.minor}`
      : '';

  return `${majorWords} ${currencyInfo.major}${minorWords} Only`;
};

export const handleAmountInWord = (
  fieldValue: FieldValue,
  taxValue: number | null
): FieldValue => {
  if (taxValue !== null && taxValue !== 0) {
    return {
      ...fieldValue,
      value: amountToWordsByCurrency(
        taxValue,
        fieldValue?.currency?.value ?? 'INR'
      ),
    };
  }
  if (fieldValue.value === 'Zero' || !taxValue) {
    return { ...fieldValue, value: '' };
  }
  return fieldValue;
};

export const getValue = (fields: unknown, key: string): number | null => {
  const field = (fields as Record<string, FieldValue | undefined>)?.[key];
  const value = field?.value;

  if (typeof value === 'number') return value;
  if (typeof value === 'string') {
    const trimmed = value.trim();
    const isValid = /^-?\d+(\.\d+)?$/.test(trimmed);
    if (!isValid) return null;

    const num = Number(trimmed);
    return Number.isNaN(num) ? null : num;
  }
  return null;
};

export const getTaxValue = (fields: unknown): number | null => {
  const taxValues = [
    getValue(fields, 'cgstAmount'),
    getValue(fields, 'sgstAmount'),
    getValue(fields, 'igstAmount'),
    getValue(fields, 'vatAmount'),
    getValue(fields, 'serviceCharge'),
  ];

  const total = taxValues.reduce(
    (sum, value) => (value ? (sum ?? 0) + value : sum),
    0
  );

  return Number(total) > 0 ? total : null;
};
export const toggleFullscreen = (ref: React.RefObject<HTMLElement>) => {
  const elem = ref.current;
  if (!elem) return;

  const isFullscreen = !!document.fullscreenElement;

  if (isFullscreen) {
    document.exitFullscreen().catch((err) => {
      console.error('Error exiting fullscreen:', err);
    });
  } else {
    const el = elem as HTMLElement & {
      webkitRequestFullscreen?: () => Promise<void>;
      msRequestFullscreen?: () => Promise<void>;
    };

    if (el.requestFullscreen) {
      el.requestFullscreen().catch((err) =>
        console.error('Fullscreen error:', err)
      );
    } else if (el.webkitRequestFullscreen) {
      el.webkitRequestFullscreen().catch((err) =>
        console.error('Safari fullscreen error:', err)
      );
    } else if (el.msRequestFullscreen) {
      el.msRequestFullscreen().catch((err) =>
        console.error('IE fullscreen error:', err)
      );
    }
  }
};

export function getColumnLetter(index: number) {
  let letter = '';
  while (index >= 0) {
    letter = String.fromCharCode((index % 26) + 65) + letter;
    index = Math.floor(index / 26) - 1;
  }
  return letter;
}

export function getColorByConfidence(confidence: number): string {
  if (confidence >= 0.85) return '#d4edda'; // green
  if (confidence >= 0.7) return '#fff3cd'; // yellow
  if (confidence >= 0.5) return '#ffeeba'; // orange
  return '#f8d7da'; // red
}
