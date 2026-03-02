import moment from 'moment';
import {
  CONTENT_TYPE,
  DATE_FORMATS,
  ERROR,
  PARSER,
  CURRENCY_CODES,
} from '../../../../Shared/Constants';
import { SocketFile } from '../../../../Store/Common';
import CustomProgressBar from '../../CustomProgressBar/CustomProgressBar';
import { TableColumn } from '../../CustomTable/helpers/interface';
import { ButtonActions, ListingStatus, ListingStatusPayload } from './enum';
import { Invoice } from './interface';

const DEFAULT_VALUE = '--';

export const generateStatusPayload = (filterStatus: string) => {
  let statusPayload: ListingStatusPayload | undefined;

  switch (filterStatus) {
    case ListingStatus.All:
      statusPayload = undefined;
      break;
    case ListingStatus.Approved:
      statusPayload = ListingStatusPayload.approved;
      break;
    default:
      statusPayload = ListingStatusPayload.pending;
  }
  return statusPayload;
};

export function getInvoiceTableColumns(params: {
  isAllSelected: boolean;
  selectedIds: number[];
  handleSelectAll: (e: React.ChangeEvent<HTMLInputElement>) => void;
  handleCheckboxChange: (id: number) => void;
  handleListAction: (action: ButtonActions, id: number) => void;
  handleActionBtnDisablity: (action: ButtonActions, status: number) => boolean;
  formatCurrency: (currency: string, amount: number) => string;
  getStatusText: (status: ListingStatusPayload) => string;
  getStatusClass: (status: ListingStatusPayload) => string;
  actionButtons: {
    key: ButtonActions;
    icon: string;
    alt: string;
    className?: string;
  }[];
  getSocketFiles: SocketFile[];
}): TableColumn<Invoice>[] {
  const {
    isAllSelected,
    selectedIds,
    handleSelectAll,
    handleCheckboxChange,
    handleListAction,
    handleActionBtnDisablity,
    formatCurrency,
    getStatusText,
    getStatusClass,
    actionButtons,
  } = params;

  return [
    {
      header: (
        <div className="checkbox-invoice custom-checkbox">
          <input
            type="checkbox"
            checked={isAllSelected}
            onChange={handleSelectAll}
            aria-label="Select all invoices"
          />
        </div>
      ),
      accessor: 'id',
      render: (row) => (
        <div className="checkbox-invoice custom-checkbox">
          <input
            type="checkbox"
            checked={selectedIds.includes(row.id)}
            onChange={() => handleCheckboxChange(row.id)}
            aria-label={`Select invoice ${row.invoiceNo}`}
          />
        </div>
      ),
    },
    {
      header: 'Invoice Id',
      accessor: 'id',
      showSkeleton: true,
    },
    {
      header: 'Invoice No',
      accessor: 'invoiceNo',
      sortable: true,
      sortKey: 'invoiceNo',
      render: (row) => row?.invoiceNo || row?.invoice_no || DEFAULT_VALUE,
      showSkeleton: true,
    },
    {
      header: 'Vendor',
      accessor: 'vendor',
      sortable: true,
      sortKey: 'vendor',
      render: (row) => row?.vendor || row?.vendor_name || DEFAULT_VALUE,
      showSkeleton: true,
    },
    {
      header: 'Amount',
      render: (row) => {
        const currency = row.currency || CURRENCY_CODES.INR;
        // console.log('amount: ', row.amount, 'row id: ', row.id);
        // console.log('currency: ', currency);
        const displayValue = row.amount
          ? `${formatCurrency(currency, Number(row.amount))} (${currency})`
          : DEFAULT_VALUE;
        return displayValue;
      },
      accessor: 'status',
      sortable: true,
      sortKey: 'amount',
      showSkeleton: true,
    },
    {
      header: 'Invoice Date',
      accessor: 'date',
      render: (row) => row?.date || row?.invoice_date || DEFAULT_VALUE,
      showSkeleton: true,
    },
    {
      header: 'Uploaded At',
      render: (row) => {
        const utcTime = moment.utc(row.createdAt);
        const localTime = utcTime.local();
        return localTime.isValid()
          ? localTime.format(DATE_FORMATS.DATE_TIME)
          : DEFAULT_VALUE;
      },
      accessor: 'createdAt',
      sortable: true,
      sortKey: 'createdAt',
      showSkeleton: true,
    },
    {
      header: 'Status',
      render: (row) => (
        <span className={getStatusClass(row.status)}>
          {getStatusText(row.status)}
          {row.status === ListingStatusPayload.processing && (
            <CustomProgressBar percentage={row.percentage || '0'} />
          )}
        </span>
      ),
      accessor: 'status',
    },

    {
      header: 'Actions',
      render: (row) => (
        <div className="invoice-list__actions">
          {actionButtons.map(({ key, icon, alt, className }) => (
            <button
              key={key}
              type="button"
              className={`invoice-list__action-button ${className}`}
              onClick={() => handleListAction(key, row.id)}
              disabled={handleActionBtnDisablity(key, row.status)}
            >
              <img src={icon} alt={alt} />
            </button>
          ))}
        </div>
      ),
      accessor: 'status',
    },
  ];
}

function parseXML(xmlString: string): Document | null {
  try {
    const parser = new DOMParser();
    const xmlDoc = parser.parseFromString(xmlString, CONTENT_TYPE.XML);
    const hasError = xmlDoc.getElementsByTagName(ERROR.PARSER).length > 0;
    return hasError ? null : xmlDoc;
  } catch {
    return null;
  }
}

export function analyzeTallyResponse(xmlString: string): {
  created: number;
  altered: number;
  hasError: boolean;
  lineError?: string;
  exception?: string;
} {
  const xml = parseXML(xmlString);
  if (!xml) return { created: 0, altered: 0, hasError: true };

  const getTagValue = (tag: string): string =>
    xml.getElementsByTagName(tag)?.[0]?.textContent?.trim() ?? '';

  const created = parseInt(getTagValue(PARSER.CREATED), 10) || 0;
  const altered = parseInt(getTagValue(PARSER.ALTERED), 10) || 0;
  const lineError = getTagValue(PARSER.LINEERROR);
  const exception = getTagValue(PARSER.EXCEPTION);

  return {
    created,
    altered,
    hasError: !!lineError || !!exception,
    lineError: lineError || undefined,
    exception: exception || undefined,
  };
}
