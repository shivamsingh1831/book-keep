// libs
import { useEffect, useRef } from 'react';
import jspreadsheet, { WorksheetInstance } from 'jspreadsheet-ce';

// styles
import 'jsuites/dist/jsuites.css';
import 'jspreadsheet-ce/dist/jspreadsheet.css';

// constants and utils
import {
  DynamicField,
  DynamicFieldArrayItem,
} from '../../../Services/Api/Constants';
import {
  extractCellValue,
  getColumnConfig,
  calculateMiscellaneous,
} from './helper/utils';
import { FIELD_KEYS } from './helper/constants';
import { NUMBER, STRINGS } from '../../../Shared/Constants';

interface EditableTableProps {
  fields: DynamicFieldArrayItem | DynamicField;
  invoiceId?: string;
  totalAmount: number;
  total?: number;
  // onChange?: (newValue: string, fieldKey: string) => void;
}

export default function AmountTable({
  fields,
  invoiceId,
  totalAmount,
  total,
  // onChange,
}: EditableTableProps) {
  console.log(total);
  const spreadsheetRef = useRef<HTMLDivElement | null>(null);
  const instanceRef = useRef<WorksheetInstance[] | null>(null);
  const misscellaneousAmount = calculateMiscellaneous(fields as DynamicField);
  const taxAmount =
    fields?.['totalTaxAmount' as keyof DynamicField]?.['value' as string];
  useEffect(() => {
    if (spreadsheetRef.current && !instanceRef.current) {
      const titles = Object.keys(fields).filter(
        (key) =>
          key !== FIELD_KEYS.TAX_AMOUNT_IN_WORDS &&
          key !== FIELD_KEYS.SERVICE_CHARGE_RATE
      );
      const columns = titles.map((key) => getColumnConfig(key));

      const data = titles.map((key) => {
        const fieldsRecord = fields as
          | Record<string, { value?: any }>
          | null
          | undefined;

        return extractCellValue(fieldsRecord?.[key]?.value);
      });

      instanceRef.current = jspreadsheet(spreadsheetRef.current, {
        worksheets: [
          {
            data: [data],
            columns,
          },
        ],
        parseFormulas: false,
      });
    }

    return () => {
      if (spreadsheetRef.current) {
        spreadsheetRef.current.innerHTML = '';
        instanceRef.current = null;
      }
    };
  }, []); // Only run once on mount

  // Update data when fields change without re-rendering the entire spreadsheet
  useEffect(() => {
    if (instanceRef.current && instanceRef.current[0]) {
      const titles = Object.keys(fields).filter(
        (key) =>
          key !== FIELD_KEYS.TAX_AMOUNT_IN_WORDS &&
          key !== FIELD_KEYS.SERVICE_CHARGE_RATE
      );

      const newData = titles.map((key) => {
        const fieldsRecord = fields as
          | Record<string, { value?: any }>
          | null
          | undefined;

        return extractCellValue(fieldsRecord?.[key]?.value);
      });

      // Update the data in the existing spreadsheet instance
      instanceRef.current[0].setData([newData]);
    }
  }, [fields, invoiceId, totalAmount]);
  return (
    <div className="spreadsheet-outer">
      <div className="excel-container">
        <div ref={spreadsheetRef} />
      </div>
      <div className="legend-container">
        <div />
        <div className="total-container ">
          <div className="total-amount">
            {STRINGS.TOTAL_TAX_AMOUNT} {taxAmount}
          </div>
          <div className="total-amount">
            {STRINGS.MISCELLANEOUS_AMOUNT}{' '}
            {misscellaneousAmount.toFixed(NUMBER.TWO)}
          </div>
        </div>
      </div>
    </div>
  );
}
