export const FIELD_KEYS = {
  QUANTITY: 'quantity',
  RATE: 'rate',
  DISCOUNT: 'discount',
  AMOUNT: 'amount',
  CGST_RATE: 'cgstRate',
  SGST_RATE: 'sgstRate',
  IGST_RATE: 'igstRate',
  VAT_RATE: 'vatRate',
  GRAND_TOTAL: 'grandTotal',
  INVOICE: 'invoice',
  CGST_AMOUNT: 'cgstAmount',
  SGST_AMOUNT: 'sgstAmount',
  IGST_AMOUNT: 'igstAmount',
  VAT_AMOUNT: 'vatAmount',
  TAXABLE_VALUE: 'taxableValue',
  TOTAL_TAX_AMOUNT: 'totalTaxAmount',
  TOTAL_VAT_AMOUNT: 'totalVatAmount',
  TOTAL_CGST_AMOUNT: 'totalCgstAmount',
  TOTAL_IGST_AMOUNT: 'totalIgstAmount',
  TOTAL_SGST_AMOUNT: 'totalSgstAmount',
  TAX_AMOUNT_IN_WORDS: 'taxAmountInWords',
  SERVICE_CHARGE_RATE: 'serviceChargeRate',
  ID: 'id',
} as const;

export const EDITABLE_ITEM_FIELD_TITLE = [
  FIELD_KEYS.QUANTITY,
  FIELD_KEYS.RATE,
  FIELD_KEYS.DISCOUNT,
  FIELD_KEYS.AMOUNT,
  FIELD_KEYS.CGST_RATE,
  FIELD_KEYS.SGST_RATE,
  FIELD_KEYS.IGST_RATE,
  FIELD_KEYS.VAT_RATE,
] as const;

export const STYLE = {
  APPROVED_BUTTON_CSS:
    'cursor: pointer; padding:5px;  position: absolute; top: 3px; right: 5px;z-index: 10;',
};
