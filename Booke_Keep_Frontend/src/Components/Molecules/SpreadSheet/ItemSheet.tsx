// libs
import { useEffect, useRef, useCallback } from 'react';
import jspreadsheet, { CellValue, WorksheetInstance } from 'jspreadsheet-ce';

// styles
import 'jsuites/dist/jsuites.css';
import 'jspreadsheet-ce/dist/jspreadsheet.css';
import './editableItem.css';

// constants and utils
import {
  extractNumber,
  extractCellValue,
  getColumnConfig,
  formatValue,
  isApprovedValueValid,
} from './helper/utils';
import { FIELD_KEYS, STYLE } from './helper/constants';
import { NUMBER, STRINGS, ValidFieldFlags } from '../../../Shared/Constants';
import IMAGES from '../../../Shared/Images';

// types
import {
  DynamicField,
  DynamicFieldArrayItem,
} from '../../../Services/Api/Constants';
import { formatCamelCase } from '../../../Shared/functions';

interface EditableItemTableProps {
  fields: DynamicField | DynamicFieldArrayItem;
  totalAmount: number;
  invoiceId?: string;
  setTotalAmount: (total: number) => void;
  total: number;
  setTotal: (arg: number) => void;
  onChange?: (newValue: string, fieldKey: string, id: number) => void;
  onApproveClick: (
    approvedValue: any,
    newFieldValue: any,
    isValid: any,
    fieldKey: string,
    id?: number
  ) => void;
  setIsValidFieldsFlag: React.Dispatch<React.SetStateAction<ValidFieldFlags>>;
}

export default function ItemTable({
  fields,
  onChange,
  onApproveClick,
  setTotalAmount,
  totalAmount,
  invoiceId,
  total,
  setTotal,
  setIsValidFieldsFlag,
}: EditableItemTableProps) {
  const spreadsheetRef = useRef<HTMLDivElement | null>(null);
  const instanceRef = useRef<WorksheetInstance[] | null>(null);
  const isInitializedRef = useRef(false);
  const previousFieldsRef = useRef<DynamicField | DynamicFieldArrayItem>([]);
  console.log(invoiceId, 'invoiceId');
  console.log(fields, 'fields');
  // Effect to handle invoice changes and reset component state
  useEffect(() => {
    if (
      Array.isArray(fields) &&
      fields.length > 0 &&
      Array.isArray(previousFieldsRef.current) &&
      previousFieldsRef.current.length > 0
    ) {
      // Compare invoice IDs instead of all data
      const currentInvoiceId = fields[0]?.invoice;
      const previousInvoiceId = previousFieldsRef.current[0]?.invoice;

      if (currentInvoiceId !== previousInvoiceId) {
        // This is a different invoice, reset everything
        isInitializedRef.current = false;
        instanceRef.current = null;
        if (spreadsheetRef.current) {
          spreadsheetRef.current.innerHTML = '';
        }
        document
          .querySelectorAll('.tick-icon-parent')
          .forEach((el) => el.remove());
        previousFieldsRef.current = fields;
      }
    }
  }, [fields]);

  // Memoized function to process data
  const processData = useCallback(
    (fieldsData: DynamicField | DynamicFieldArrayItem) => {
      if (!Array.isArray(fieldsData) || fieldsData.length === 0)
        return {
          data: [],
          totals: {
            TotalAmount: 0,
            Total: 0,
            cgst: 0,
            sgst: 0,
            igst: 0,
            vat: 0,
          },
        };

      const titles = Object.keys(fieldsData[0]).filter(
        (key) => key !== FIELD_KEYS.ID && key !== FIELD_KEYS.INVOICE
      );
      if (titles.length > 0) {
        titles.push(FIELD_KEYS.GRAND_TOTAL);
      }

      let TotalAmount = 0;
      let Total = 0;
      let cgst = 0;
      let sgst = 0;
      let igst = 0;
      let vat = 0;

      const data = fieldsData.map((item) => {
        const baseAmount = extractNumber(item[FIELD_KEYS.AMOUNT]);
        const cgstAmount = extractNumber(item[FIELD_KEYS.CGST_AMOUNT]);
        const sgstAmount = extractNumber(item[FIELD_KEYS.SGST_AMOUNT]);
        const igstAmount = extractNumber(item[FIELD_KEYS.IGST_AMOUNT]);
        const vatAmount = extractNumber(item[FIELD_KEYS.VAT_AMOUNT]);

        const grandTotal =
          baseAmount + cgstAmount + sgstAmount + igstAmount + vatAmount;

        Total += grandTotal;
        cgst += cgstAmount;
        sgst += sgstAmount;
        igst += igstAmount;
        vat += vatAmount;
        TotalAmount += baseAmount;

        return titles.map((key) => {
          switch (key) {
            case FIELD_KEYS.GRAND_TOTAL:
              return grandTotal.toFixed(NUMBER.TWO);

            default:
              return extractCellValue(item[key]);
          }
        });
      });

      return {
        data,
        totals: {
          TotalAmount: +TotalAmount.toFixed(NUMBER.TWO),
          Total: +Total.toFixed(2),
          cgst: +cgst.toFixed(NUMBER.TWO),
          sgst: +sgst.toFixed(NUMBER.TWO),
          igst: +igst.toFixed(NUMBER.TWO),
          vat: +vat.toFixed(NUMBER.TWO),
        },
      };
    },
    []
  );
  // Function to add approve icons
  const addApproveIcons = useCallback(
    (fieldsData: DynamicField | DynamicFieldArrayItem, titles: string[]) => {
      const sheet = instanceRef.current?.[0];
      if (!sheet) return;

      const table = spreadsheetRef.current?.querySelector('table');
      if (!table) return;

      // Remove existing icons first
      document
        .querySelectorAll('.tick-icon-parent')
        .forEach((el) => el.remove());

      const rows = Array.from(table.querySelectorAll('tbody tr'));

      rows.forEach((rowEl, rowIndex) => {
        const cells = Array.from(rowEl.querySelectorAll('td'));

        cells.forEach((cellEl, colIndex) => {
          if (colIndex === 0) return;
          const key = titles[colIndex - 1];
          const cellData = Array.isArray(fieldsData)
            ? fieldsData[rowIndex]?.[key]
            : undefined;

          if (
            typeof cellData === 'object' &&
            cellData !== null &&
            'value' in cellData &&
            isApprovedValueValid(cellData.value)
          ) {
            const { value } = cellData;
            const { confidenceScore } = cellData;
            const { approved } = cellData;

            let showTooltip = false;
            showTooltip = !approved;

            if (!showTooltip) return;

            const iconDiv = document.createElement('div');
            iconDiv.className = 'tick-icon-parent';
            const icon = document.createElement('img');
            icon.src = IMAGES.tickIcon;
            icon.alt = 'Info';
            icon.className = 'extracted-field__approve-btn';
            icon.style.cssText = STYLE.APPROVED_BUTTON_CSS;

            const approveField = () => {
              const fieldKey = titles[colIndex - 1];
              const rowField = Array.isArray(fieldsData)
                ? fieldsData[rowIndex]
                : undefined;
              if (rowField && 'id' in rowField) {
                onApproveClick(
                  true,
                  formatValue(fieldKey, value as CellValue),
                  true,
                  fieldKey,
                  rowField.id
                );
                onChange?.(String(value), fieldKey, rowField.id);
              }
            };

            icon.addEventListener('click', approveField);
            cellEl.style.position = 'relative';
            if (Number(confidenceScore) < 0.5) {
              cellEl.style.backgroundColor = '#F4B6B6';
              iconDiv.className = 'tick-icon-parent error';
            }
            iconDiv.appendChild(icon);
            cellEl.appendChild(iconDiv);
          }
        });
      });
    },
    [onApproveClick, onChange]
  );
  // Initialize spreadsheet
  useEffect(() => {
    if (
      Array.isArray(fields) &&
      fields.length > 0 &&
      spreadsheetRef.current &&
      !isInitializedRef.current
    ) {
      const titles = Object.keys(fields[0]).filter(
        (key) => key !== FIELD_KEYS.ID && key !== FIELD_KEYS.INVOICE
      );
      if (titles.length > 0) {
        titles.push(FIELD_KEYS.GRAND_TOTAL);
      }
      const columns = titles.map((key) => getColumnConfig(key));

      const { data, totals } = processData(fields);

      setTotalAmount(totals.TotalAmount);
      setTotal(totals.Total);

      instanceRef.current = jspreadsheet(spreadsheetRef.current, {
        worksheets: [
          {
            data,
            columns,
          },
        ],
        parseFormulas: false,
        oneditionend: (_worksheet, _cell, x, y, newValue, _oldValue) => {
          const sheet = instanceRef.current?.[0];
          if (!sheet) return;

          const rowIndex = Number(y);
          const colIndex = Number(x);

          const rowField = fields[rowIndex];
          const fieldKey = titles[colIndex];
          const id = rowField?.id;
          const valueToSend: CellValue = newValue;

          if (onChange && id) {
            onChange(formatValue(fieldKey, valueToSend), fieldKey, id);
            setIsValidFieldsFlag((prev) => ({
              ...prev,
              [`item ${rowIndex + 1}_${formatCamelCase(fieldKey)}`]: true,
            }));
          }
        },
      });

      isInitializedRef.current = true;
      previousFieldsRef.current = fields;

      // Add approve icons after initialization
      setTimeout(() => {
        addApproveIcons(fields, titles);
      }, 0);
    }
  }, [
    fields,
    processData,
    onApproveClick,
    onChange,
    setTotal,
    setTotalAmount,
    setIsValidFieldsFlag,
    addApproveIcons,
  ]);

  // Update data when fields change (without recreating the instance)
  useEffect(() => {
    if (
      isInitializedRef.current &&
      instanceRef.current &&
      Array.isArray(fields)
    ) {
      const sheet = instanceRef.current[0];
      if (!sheet) return;

      // Only update if fields actually changed
      // if (
      //   JSON.stringify(previousFieldsRef.current) !== JSON.stringify(fields)
      // ) {
      const { data, totals } = processData(fields);
      // Update the spreadsheet data
      sheet.setData(data);

      // Update totals
      setTotalAmount(totals.TotalAmount);
      setTotal(totals.Total);

      // Update approve icons
      const titles = Object.keys(fields[0]).filter(
        (key) => key !== FIELD_KEYS.ID && key !== FIELD_KEYS.INVOICE
      );
      if (titles.length > 0) {
        titles.push(FIELD_KEYS.GRAND_TOTAL);
      }

      setTimeout(() => {
        addApproveIcons(fields, titles);
      }, 0);

      previousFieldsRef.current = fields;
    }
  }, [addApproveIcons, fields, processData, setTotal, setTotalAmount]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      // Clean up the DOM
      if (spreadsheetRef.current) {
        spreadsheetRef.current.innerHTML = '';
      }

      // Remove all approve icons and tooltips
      document
        .querySelectorAll('.tick-icon-parent')
        .forEach((el) => el.remove());
      document.querySelectorAll('.info-tooltip').forEach((el) => el.remove());

      // Reset initialization flags
      isInitializedRef.current = false;
      previousFieldsRef.current = [];
      instanceRef.current = null;
    };
  }, []);

  return (
    <div className="spreadsheet-outer">
      <div className="excel-container">
        <div ref={spreadsheetRef} />
      </div>
      <div className="legend-container">
        <div className="legend-containerin">
          <div className="legend-item">
            <span
              className="legend-color"
              style={{ backgroundColor: '#F4B6B6' }}
            />
            <span>{STRINGS.LOW_CONFIDENCE} (&lt; 0.5)</span>
          </div>
        </div>

        <div className="total-container">
          <div className="total-amount">
            {STRINGS.TOTAL_AMOUNT} {totalAmount.toFixed(NUMBER.TWO)}
          </div>
          <div className="total-amount">
            {STRINGS.GRAND_TOTAL} {total.toFixed(NUMBER.TWO)}
          </div>
        </div>
      </div>
    </div>
  );
}
