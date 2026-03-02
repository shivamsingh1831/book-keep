// types
import { CellValue } from 'jspreadsheet-ce';
import {
  DynamicField,
  DynamicFieldArrayItem,
} from '../../../../Services/Api/Constants';
import { ColumnConfig } from './types';

export const parseNumber = (val: CellValue | null): number => {
  if (typeof val === 'string') {
    return parseFloat(val.replace(/,/g, ''));
  }
  return parseFloat(String(val));
};

export function getColumnLetter(index: number) {
  let letter = '';
  while (index >= 0) {
    letter = String.fromCharCode((index % 26) + 65) + letter;
    index = Math.floor(index / 26) - 1;
  }
  return letter;
}

export const extractNumber = (data: number | DynamicField | string): number => {
  if (typeof data === 'object' && data !== null && 'value' in data) {
    const fixedNumber = Number(data.value);
    return Number(fixedNumber.toFixed(2)) ?? 0;
  }
  if (typeof data === 'string') {
    return Number(Number(data).toFixed(2)) ?? 0;
  }
  if (typeof data === 'number') return Number(data.toFixed(2)) ?? 0;
  return 0;
};

export const extractCellValue = (val: any) => {
  if (typeof val === 'object' && val !== null && 'value' in val) {
    const nestedValue = val.value;
    if (!nestedValue) return '';
    if (['string', 'number', 'boolean'].includes(typeof nestedValue)) {
      return nestedValue;
    }
    return '';
  }
  if (!val || val === '0') return '';
  if (['string', 'number', 'boolean'].includes(typeof val)) {
    return val;
  }

  return '';
};

export function getColumnConfig(key: string): ColumnConfig {
  const formattedTitle =
    key.charAt(0).toUpperCase() + key.slice(1).replace(/([A-Z])/g, ' $1');

  const baseColumn = {
    title: formattedTitle.trim(),
    width: key === 'description' ? 240 : 120,
  };

  switch (key) {
    case 'quantity':
    case 'rate':
    case 'discount':
    case 'cgstRate':
    case 'sgstRate':
    case 'igstRate':
    case 'vatRate':
      return {
        ...baseColumn,
        type: 'text',
        mask: '0.00',
        validate: (value: any) => {
          return /^-?\d+(\.\d+)?$/.test(String(value).trim());
        },
      };

    case 'amount':
    case 'vatAmount':
    case 'cgstAmount':
    case 'sgstAmount':
    case 'igstAmount':
      return {
        ...baseColumn,
        type: 'numeric',
        mask: '0.00',
        readOnly: true,
      };

    case 'grandTotal':
      return {
        ...baseColumn,
        type: 'numeric',
        mask: '0.00',
        readOnly: true,
      };

    case 'hsnCode':
    case 'description':
    case 'unit':
      return {
        ...baseColumn,
        type: 'text',
      };

    default:
      return {
        ...baseColumn,
        width: 180,
        readOnly: true,
        type: 'text' as const,
        mask: '0.00',
      };
  }
}

export function getTitleIndices(
  titles: string[],
  keys: string[]
): Record<string, number> {
  return keys.reduce(
    (acc, key) => {
      acc[key] = titles.indexOf(key);
      return acc;
    },
    {} as Record<string, number>
  );
}

export function formatValue(key: string, value: CellValue): string {
  const monetaryKeys = [
    'quantity',
    'amount',
    'discount',
    'rate',
    'cgstRate',
    'sgstRate',
    'igstRate',
    'vatRate',
    'taxableValue',
    'totalTaxAmount',
    'totalVatAmount',
    'totalSgstAmount',
    'totalIgstAmount',
    'totalCgstAmount',
    'cgstAmount',
    'sgstAmount',
    'igstAmount',
    'vatAmount',
  ];
  if (String(value).trim() === '') return '';
  const num = Number(value);
  if (monetaryKeys.includes(key) && !isNaN(num)) {
    return num.toFixed(2);
  }

  return String(value ?? '');
}

export function isApprovedValueValid(value: any): boolean {
  if (!value) return false;
  const str = String(value).trim();
  if (!str) return false;
  return true;
}

export const calculateTotalTax = ({
  cgst = 0,
  sgst = 0,
  igst = 0,
  vat = 0,
}: {
  cgst: number;
  igst: number;
  sgst: number;
  vat: number;
}): number => {
  return cgst + sgst + igst + vat;
};

export function calculateMissingValue({
  amount,
  quantity,
  rate,
  discount,
}: {
  amount?: number | string;
  quantity?: number | string;
  rate?: number | string;
  discount?: number | string;
}): { amount: number; quantity: number; rate: number } {
  const toNumber = (value: string | number | undefined): number => {
    if (typeof value === 'number') return value;
    if (typeof value === 'string' && value.trim() !== '') {
      const parsed = parseFloat(value);
      return isNaN(parsed) ? 0 : parsed;
    }
    return 0;
  };

  const toFixed = (val: number) => Number(val.toFixed(2));

  const amt = toNumber(amount);
  const qty = toNumber(quantity);
  const rt = toNumber(rate);
  const disc = toNumber(discount);

  const hasQty = qty !== 0;
  const hasRt = rt !== 0;
  const hasAmt = amt !== 0;

  if (hasAmt && hasQty && hasRt) {
    const expectedAmount = qty * rt - disc;
    return {
      amount: toFixed(expectedAmount),
      quantity: toFixed(qty),
      rate: toFixed(rt),
    };
  }

  if (hasAmt && hasQty) {
    const calcRate = (amt + disc) / qty;
    return {
      amount: toFixed(amt),
      quantity: toFixed(qty),
      rate: toFixed(calcRate),
    };
  }

  if (hasAmt && hasRt) {
    const calcQty = (amt + disc) / rt;
    return {
      amount: toFixed(amt),
      quantity: toFixed(calcQty),
      rate: toFixed(rt),
    };
  }

  if (hasQty && hasRt) {
    const calcAmt = qty * rt - disc;
    return {
      amount: toFixed(calcAmt),
      quantity: toFixed(qty),
      rate: toFixed(rt),
    };
  }

  return {
    amount: toFixed(amt),
    quantity: toFixed(qty),
    rate: toFixed(rt),
  };
}

export interface TaxCalculationInput {
  amount?: number | string;
  sgstRate?: number | string;
  sgstAmount?: number | string;
  cgstRate?: number | string;
  cgstAmount?: number | string;
  igstRate?: number | string;
  igstAmount?: number | string;
  vatRate?: number | string;
  vatAmount?: number | string;
}

export interface TaxCalculationOutput {
  sgstRate: number;
  sgstAmount: number;
  cgstRate: number;
  cgstAmount: number;
  igstRate: number;
  igstAmount: number;
  vatRate: number;
  vatAmount: number;
}
export function calculateCompleteTaxValues(
  input: TaxCalculationInput
): TaxCalculationOutput {
  const toNumber = (val?: number | string): number => {
    if (typeof val === 'number') return val;
    if (typeof val === 'string' && val.trim() !== '') {
      const parsed = parseFloat(val);
      return isNaN(parsed) ? 0 : parsed;
    }
    return 0;
  };

  const round = (val: number): number => Number(val.toFixed(2));

  const amount = toNumber(input.amount);

  if (!amount) {
    return {
      sgstRate: 0,
      sgstAmount: 0,
      cgstRate: 0,
      cgstAmount: 0,
      igstRate: 0,
      igstAmount: 0,
      vatRate: 0,
      vatAmount: 0,
    };
  }

  const sgstRate = toNumber(input.sgstRate);
  let sgstAmount = toNumber(input.sgstAmount);

  if (sgstRate && !input.sgstAmount) {
    sgstAmount = (amount * sgstRate) / 100;
  } else if (sgstAmount && !input.sgstRate) {
    input.sgstRate = (sgstAmount / amount) * 100;
  } else if (sgstRate && sgstAmount) {
    sgstAmount = (sgstRate / 100) * amount;
  }

  const cgstRate = toNumber(input.cgstRate);
  let cgstAmount = toNumber(input.cgstAmount);
  if (cgstRate && !input.cgstAmount) {
    cgstAmount = (amount * cgstRate) / 100;
  } else if (cgstAmount && !input.cgstRate) {
    input.cgstRate = (cgstAmount / amount) * 100;
  } else if (cgstRate && cgstAmount) {
    cgstAmount = (cgstRate / 100) * amount;
  }

  const igstRate = toNumber(input.igstRate);
  let igstAmount = toNumber(input.igstAmount);
  if (igstRate && !input.igstAmount) {
    igstAmount = (amount * igstRate) / 100;
  } else if (igstAmount && !input.igstRate) {
    input.igstRate = (igstAmount / amount) * 100;
  } else if (igstRate && igstAmount) {
    igstAmount = (igstRate / 100) * amount;
  }

  const vatRate = toNumber(input.vatRate);
  let vatAmount = toNumber(input.vatAmount);
  if (vatRate && !input.vatAmount) {
    vatAmount = (amount * vatRate) / 100;
  } else if (vatAmount && !input.vatRate) {
    input.vatRate = (vatAmount / amount) * 100;
  } else if (vatRate && vatAmount) {
    vatAmount = (vatRate / 100) * amount;
  }

  return {
    sgstRate: round(toNumber(input.sgstRate)),
    sgstAmount: round(sgstAmount),
    cgstRate: round(toNumber(input.cgstRate)),
    cgstAmount: round(cgstAmount),
    igstRate: round(toNumber(input.igstRate)),
    igstAmount: round(igstAmount),
    vatRate: round(toNumber(input.vatRate)),
    vatAmount: round(vatAmount),
  };
}

export const calculateMiscellaneous = (fields: DynamicField): number => {
  const shippingValue =
    fields['shipping' as keyof typeof fields]?.['value' as keyof typeof fields];
  const serviceChargeValue =
    fields['serviceCharge' as keyof typeof fields]?.[
      'value' as keyof typeof fields
    ];

  return extractNumber(shippingValue) + extractNumber(serviceChargeValue);
};

function getConfidenceScore(
  updatedValue: number,
  previousValue: number,
  previousConfidenceScore: number,
  key: string,
  backenedValue?: number,
  backenedConfidenceScore?: number | undefined
) {
  if (updatedValue === previousValue) {
    return previousConfidenceScore ?? 0;
  }
  if (updatedValue === backenedValue) {
    return backenedConfidenceScore ?? 0;
  }
  if (key === 'tax' && updatedValue === 0) {
    return previousConfidenceScore ?? 0;
  }

  return 0;
}
const getApprovedStatus = (
  updatedValue: number,
  previousValue: number,
  previousApproved: boolean | undefined,
  key: string,
  backenedValue?: number,
  backenedApproved?: boolean | undefined
): boolean => {
  if (updatedValue === previousValue) {
    return previousApproved ?? false;
  }
  if (updatedValue === backenedValue) {
    return backenedApproved ?? false;
  }
  if (key === 'tax' && updatedValue === 0) {
    return previousApproved ?? false;
  }

  return false;
};

export function getUpdatedField<DynamicField>(
  previousValue: number,
  updatedValue: number,
  field: DynamicField,
  backenedValue?: number,
  backenedApproved?: boolean,
  backenedConfidenceScore?: number
): DynamicField {
  return {
    ...(typeof field === 'object' ? field : {}),
    value: updatedValue,
    confidenceScore: getConfidenceScore(
      updatedValue,
      previousValue,
      Number(field?.['confidenceScore' as keyof typeof field]) ?? 1,
      'items',
      backenedValue,
      backenedConfidenceScore
    ),
    approved: getApprovedStatus(
      updatedValue,
      previousValue,
      Boolean(field?.['approved' as keyof typeof field]) ?? true,
      'items',
      backenedValue,
      backenedApproved
    ),
  } as DynamicField;
}

type BackendFieldProps = {
  value?: number;
  approved?: boolean;
  confidenceScore?: number;
};

export const getBackendFieldProps = (
  backendItem: Record<string, any>,
  fieldName: string
): BackendFieldProps => {
  const field = backendItem?.[fieldName];
  if (!field || typeof field !== 'object') return {};

  return {
    value: Number(field?.value),
    approved: Boolean(field?.approved),
    confidenceScore: Number(field?.confidenceScore),
  };
};

export const getUpdatedItemField = (
  fields: DynamicFieldArrayItem | DynamicField,
  backenedFields: DynamicFieldArrayItem | DynamicField = []
) => {
  if (Array.isArray(fields)) {
    const totalTax = {
      cgstAmount: 0,
      sgstAmount: 0,
      igstAmount: 0,
      vatAmount: 0,
      totalAmount: 0,
    };
    const updatedFields = fields.map((items, index) => {
      const backendItem =
        Array.isArray(backenedFields) && backenedFields[index]
          ? backenedFields[index]
          : {};
      const BackenedData = {
        amount: getBackendFieldProps(backendItem, 'amount'),
        quantity: getBackendFieldProps(backendItem, 'quantity'),
        rate: getBackendFieldProps(backendItem, 'rate'),
        sgstRate: getBackendFieldProps(backendItem, 'sgstRate'),
        cgstRate: getBackendFieldProps(backendItem, 'cgstRate'),
        igstRate: getBackendFieldProps(backendItem, 'igstRate'),
        vatRate: getBackendFieldProps(backendItem, 'vatRate'),
        vatAmount: getBackendFieldProps(backendItem, 'vatAmount'),
        cgstAmount: getBackendFieldProps(backendItem, 'cgstAmount'),
        sgstAmount: getBackendFieldProps(backendItem, 'sgstAmount'),
        igstAmount: getBackendFieldProps(backendItem, 'igstAmount'),
      };
      const Field = {
        amount: items.amount ?? {},
        quantity: items.quantity ?? {},
        rate: items.rate ?? {},
        discount: items.discount ?? {},
        sgstRate: items.sgstRate ?? {},
        cgstRate: items.cgstRate ?? {},
        igstRate: items.igstRate ?? {},
        vatRate: items.vatRate ?? {},
        sgstAmount: items.sgstAmount ?? {},
        cgstAmount: items.cgstAmount ?? {},
        igstAmount: items.igstAmount ?? {},
        vatAmount: items.vatAmount ?? {},
      };

      const previousData = {
        amount: Number(Field.amount?.['value' as keyof typeof Field.amount]),
        quantity: Number(
          Field.quantity?.['value' as keyof typeof Field.quantity]
        ),
        rate: Number(Field.rate?.['value' as keyof typeof Field.rate]),
        discount: Number(
          Field.discount?.['value' as keyof typeof Field.discount]
        ),
      };

      const updatedValue = calculateMissingValue(previousData);

      items = {
        ...items,
        amount: getUpdatedField(
          previousData.amount,
          updatedValue.amount,
          Field.amount,
          BackenedData?.amount?.value,
          BackenedData?.amount?.approved,
          BackenedData?.amount?.confidenceScore
        ),
        quantity: getUpdatedField(
          previousData.quantity,
          updatedValue.quantity,
          Field.quantity,
          BackenedData?.quantity?.value,
          BackenedData?.quantity?.approved,
          BackenedData?.quantity?.confidenceScore
        ),
        rate: getUpdatedField(
          previousData.rate,
          updatedValue.rate,
          Field.rate,
          BackenedData?.rate?.value,
          BackenedData?.rate?.approved,
          BackenedData?.rate?.confidenceScore
        ),
      };

      const previousTaxData = {
        sgstRate: Number(
          Field.sgstRate?.['value' as keyof typeof Field.sgstRate]
        ),
        sgstAmount: Number(
          Field.sgstAmount?.['value' as keyof typeof Field.sgstAmount]
        ),
        cgstRate: Number(
          Field.cgstRate?.['value' as keyof typeof Field.cgstRate]
        ),
        cgstAmount: Number(
          Field.cgstAmount?.['value' as keyof typeof Field.cgstAmount]
        ),
        vatRate: Number(Field.vatRate?.['value' as keyof typeof Field.vatRate]),
        vatAmount: Number(
          Field.vatAmount?.['value' as keyof typeof Field.vatAmount]
        ),
        igstRate: Number(
          Field.igstRate?.['value' as keyof typeof Field.igstRate]
        ),
        igstAmount: Number(
          Field.igstAmount?.['value' as keyof typeof Field.igstAmount]
        ),
      };
      const updatedTaxValues = calculateCompleteTaxValues({
        amount: updatedValue.amount,
        sgstRate: previousTaxData.sgstRate,
        sgstAmount: previousTaxData.sgstAmount,
        cgstAmount: previousTaxData.cgstAmount,
        cgstRate: previousTaxData.cgstRate,
        igstRate: previousTaxData.igstRate,
        igstAmount: previousTaxData.igstAmount,
        vatRate: previousTaxData.vatRate,
        vatAmount: previousTaxData.vatAmount,
      });

      totalTax.cgstAmount += updatedTaxValues.cgstAmount ?? 0;
      totalTax.sgstAmount += updatedTaxValues.sgstAmount ?? 0;
      totalTax.igstAmount += updatedTaxValues.igstAmount ?? 0;
      totalTax.vatAmount += updatedTaxValues.vatAmount ?? 0;
      totalTax.totalAmount += updatedValue.amount;

      items = {
        ...items,
        sgstRate: getUpdatedField(
          previousTaxData.sgstRate,
          updatedTaxValues.sgstRate,
          Field.sgstRate,
          BackenedData?.sgstRate?.value,
          BackenedData?.sgstRate?.approved,
          BackenedData?.sgstRate?.confidenceScore
        ),
        sgstAmount: getUpdatedField(
          previousTaxData.sgstAmount,
          updatedTaxValues.sgstAmount,
          Field.sgstAmount,
          BackenedData?.sgstAmount?.value,
          BackenedData?.sgstAmount?.approved,
          BackenedData?.sgstAmount?.confidenceScore
        ),
        cgstRate: getUpdatedField(
          previousTaxData.cgstRate,
          updatedTaxValues.cgstRate,
          Field.cgstRate,
          BackenedData?.cgstRate?.value,
          BackenedData?.cgstRate?.approved,
          BackenedData?.cgstRate?.confidenceScore
        ),
        cgstAmount: getUpdatedField(
          previousTaxData.cgstAmount,
          updatedTaxValues.cgstAmount,
          Field.cgstAmount,
          BackenedData?.cgstAmount?.value,
          BackenedData?.cgstAmount?.approved,
          BackenedData?.cgstAmount?.confidenceScore
        ),
        igstRate: getUpdatedField(
          previousTaxData.igstRate,
          updatedTaxValues.igstRate,
          Field.igstRate,
          BackenedData?.igstRate?.value,
          BackenedData?.igstRate?.approved,
          BackenedData?.igstRate?.confidenceScore
        ),
        igstAmount: getUpdatedField(
          previousTaxData.igstAmount,
          updatedTaxValues.igstAmount,
          Field.igstAmount,
          BackenedData?.igstAmount?.value,
          BackenedData?.igstAmount?.approved,
          BackenedData?.igstAmount?.confidenceScore
        ),
        vatRate: getUpdatedField(
          previousTaxData.vatRate,
          updatedTaxValues.vatRate,
          Field.vatRate,
          BackenedData?.vatRate?.value,
          BackenedData?.vatRate?.approved,
          BackenedData?.vatRate?.confidenceScore
        ),
        vatAmount: getUpdatedField(
          previousTaxData.vatAmount,
          updatedTaxValues.vatAmount,
          Field.vatAmount,
          BackenedData?.vatAmount?.value,
          BackenedData?.vatAmount?.approved,
          BackenedData?.vatAmount?.confidenceScore
        ),
      };
      return items;
    });
    return { updatedFields, totalTax };
  }
  return {};
};
interface PreviousAmountProps {
  cgstAmount: number;
  igstAmount: number;
  vatAmount: number;
  sgstAmount: number;
  taxableValue: number;
  totalTaxAmount: number;
}
interface UpdatedAmountProps {
  cgstAmount: number;
  igstAmount: number;
  vatAmount: number;
  sgstAmount: number;
  taxableValue: number;
}
const getUpdatedTotalTaxAmount = (
  previousAmount: PreviousAmountProps,
  updatedAmount: UpdatedAmountProps
): number => {
  let cgst = 0;
  let sgst = 0;
  let igst = 0;
  let vat = 0;

  if (updatedAmount.cgstAmount !== 0) {
    cgst = updatedAmount.cgstAmount;
  } else if (previousAmount.cgstAmount !== 0) {
    cgst = previousAmount.cgstAmount;
  }

  if (updatedAmount.sgstAmount !== 0) {
    sgst = updatedAmount.sgstAmount;
  } else if (previousAmount.sgstAmount !== 0) {
    sgst = previousAmount?.sgstAmount;
  }

  if (updatedAmount.igstAmount !== 0) {
    igst = updatedAmount.igstAmount;
  } else if (previousAmount.igstAmount !== 0) {
    igst = previousAmount.igstAmount;
  }

  if (updatedAmount.vatAmount !== 0) {
    vat = updatedAmount.vatAmount;
  } else if (previousAmount.vatAmount !== 0) {
    vat = previousAmount.vatAmount;
  }

  const totalTaxAmount = cgst + sgst + igst + vat;
  return totalTaxAmount;
};

export function buildUpdatedFieldWithFallback(
  updated: number,
  previous: number,
  field: DynamicField,
  fallbackValue: number
): DynamicField {
  return {
    ...(typeof field === 'object' ? field : {}),
    value: updated || previous || fallbackValue,
    confidenceScore: getConfidenceScore(
      updated,
      previous,
      field?.['confidenceScore' as keyof typeof field] ?? 0,
      'tax'
    ),
    approved: getApprovedStatus(
      updated,
      previous,
      field?.['approved' as keyof typeof field] ?? true,
      'tax'
    ),
  } as unknown as DynamicField;
}

export const getUpdatedTaxFields = (
  fields: DynamicField,
  totalTaxAmount: {
    cgstAmount: number;
    sgstAmount: number;
    igstAmount: number;
    vatAmount: number;
    totalAmount: number;
  }
) => {
  if (typeof fields === 'object') {
    const Field = {
      totalSgst: fields?.['totalSgstAmount' as keyof DynamicField] ?? {},
      totalCgst: fields?.['totalCgstAmount' as keyof DynamicField] ?? {},
      totalIgst: fields?.['totalIgstAmount' as keyof DynamicField] ?? {},
      totalVat: fields?.['totalVatAmount' as keyof DynamicField] ?? {},
      totalTaxable: fields?.['taxableValue' as keyof DynamicField] ?? {},
      totalTax: fields?.['totalTaxAmount' as keyof DynamicField] ?? {},
    };

    const previousAmount = {
      sgstAmount: Number(
        Field.totalSgst?.['value' as keyof typeof Field.totalSgst]
      ),
      cgstAmount: Number(
        Field.totalCgst?.['value' as keyof typeof Field.totalCgst]
      ),
      igstAmount: Number(
        Field.totalIgst?.['value' as keyof typeof Field.totalIgst]
      ),
      vatAmount: Number(
        Field.totalVat?.['value' as keyof typeof Field.totalVat]
      ),
      taxableValue: Number(
        Field.totalTaxable?.['value' as keyof typeof Field.totalTaxable]
      ),
      totalTaxAmount: Number(
        Field.totalTax?.['value' as keyof typeof Field.totalTax]
      ),
    };

    const updatedAmount = {
      cgstAmount: totalTaxAmount.cgstAmount,
      sgstAmount: totalTaxAmount.sgstAmount,
      igstAmount: totalTaxAmount.igstAmount,
      vatAmount: totalTaxAmount.vatAmount,
      taxableValue: totalTaxAmount.totalAmount,
    };

    const updatedTotalTaxAmount = getUpdatedTotalTaxAmount(
      previousAmount,
      updatedAmount
    );

    fields = {
      ...fields,
      totalSgstAmount: buildUpdatedFieldWithFallback(
        updatedAmount.sgstAmount,
        previousAmount.sgstAmount,
        Field.totalSgst,
        0
      ),
      totalCgstAmount: buildUpdatedFieldWithFallback(
        updatedAmount.cgstAmount,
        previousAmount.cgstAmount,
        Field.totalCgst,
        0
      ),
      totalVatAmount: buildUpdatedFieldWithFallback(
        updatedAmount.vatAmount,
        previousAmount.vatAmount,
        Field.totalVat,
        0
      ),
      totalIgstAmount: buildUpdatedFieldWithFallback(
        updatedAmount.igstAmount,
        previousAmount.igstAmount,
        Field.totalIgst,
        0
      ),
      taxableValue: buildUpdatedFieldWithFallback(
        updatedAmount.taxableValue,
        previousAmount.taxableValue,
        Field.totalTaxable,
        0
      ),
      totalTaxAmount: buildUpdatedFieldWithFallback(
        updatedTotalTaxAmount,
        previousAmount.totalTaxAmount,
        Field.totalTax,
        0
      ),
    };
    return fields;
  }
  return {};
};
