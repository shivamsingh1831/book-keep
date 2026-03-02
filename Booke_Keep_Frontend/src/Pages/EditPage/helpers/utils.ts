import { ExtractedData } from '../../../Services/Api/Constants';

export function reorderExtractedData(rawData: ExtractedData | null) {
  if (!rawData) return null;

  return {
    supplierDetails: rawData.supplierDetails,
    buyerDetails: rawData.buyerDetails,
    invoiceDetails: rawData.invoiceDetails,
    conversion: rawData.conversion,
    items: rawData.items,
    taxDetails: rawData.taxDetails,
    roundOff: rawData.roundOff,
    companyBankDetails: rawData.companyBankDetails,
    consigneeDetails: rawData.consigneeDetails,
  };
}
