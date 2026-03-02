import moment from 'moment';
import { DATE_FORMATS, CURRENCY_CODES } from '../../../../Shared/Constants';
import { TableColumn } from '../../CustomTable/helpers/interface';
import { DEFAULT_VALUE } from './constants';
import { BankStats } from './interface';
import { ButtonActions, ListingStatusPayload } from './enum';

export function getBankStatsTableColumns(params: {
  formatCurrency: (currency: string, amount: number) => string;
  isAllSelected: boolean;
  selectedIds: number[];
  handleSelectAll: (e: React.ChangeEvent<HTMLInputElement>) => void;
  handleCheckboxChange: (id: number) => void;
  // handleListAction: (action: string, id: number) => void;
  handleListAction: (action: ButtonActions, id: number) => void;
  getStatusText: (status: ListingStatusPayload) => string;
  getStatusClass: (status: ListingStatusPayload) => string;
  actionButtons: {
    key: ButtonActions;
    icon: string;
    alt: string;
    className?: string;
  }[];
}): TableColumn<BankStats>[] {
  const {
    formatCurrency,
    isAllSelected,
    selectedIds,
    handleSelectAll,
    handleCheckboxChange,
    handleListAction,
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
            aria-label="Select all banks"
          />
        </div>
      ),
      accessor: (row: BankStats) => (
        <div className="checkbox-invoice custom-checkbox">
          <input
            type="checkbox"
            checked={selectedIds.includes(row.id)}
            onChange={() => handleCheckboxChange(row.id)}
            aria-label={`Select bank ${row.bankName}`}
          />
        </div>
      ),
    },
    {
      header: 'ID',
      accessor: 'id' as keyof BankStats,
      sortable: true,
      sortKey: 'id' as keyof BankStats,
    },
    {
      header: 'Bank Name',
      accessor: 'bank_name' as keyof BankStats,
      sortable: true,
      sortKey: 'bank_name' as keyof BankStats,
      render: (row: BankStats) => row?.bank_name || DEFAULT_VALUE,
    },
    {
      header: 'Balance',
      render: (row: BankStats) => {
        const currency = row.currency || CURRENCY_CODES.INR;
        const displayValue = row.balance
          ? `${formatCurrency(currency, Number(row.balance))} (${currency})`
          : DEFAULT_VALUE;
        console.log('data from bank balance : ', displayValue);
        return displayValue;
      },
      accessor: 'balance' as keyof BankStats,
      sortable: true,
      sortKey: 'balance' as keyof BankStats,
    },
    {
      header: 'Created At',
      render: (row: BankStats) => {
        const utcTime = moment.utc(row.created_at);
        const localTime = utcTime.local();
        return localTime.isValid()
          ? localTime.format(DATE_FORMATS.DATE_TIME)
          : DEFAULT_VALUE;
      },
      accessor: 'created_at' as keyof BankStats,
      sortable: true,
      sortKey: 'created_at' as keyof BankStats,
    },
    {
      header: 'Status',
      render: (row: BankStats) => (
        <span className={getStatusClass(row.status)}>
          {getStatusText(row.status)}
        </span>
      ),
      accessor: 'status' as keyof BankStats,
    },
    {
      header: 'Actions',
      render: (row: BankStats) => (
        <div className="invoice-list__actions">
          {actionButtons.map(({ key, icon, alt, className }) => (
            <button
              key={key}
              type="button"
              className={`invoice-list__action-button ${className}`}
              onClick={() => handleListAction(key, row.id)}
            >
              <img src={icon} alt={alt} />
            </button>
          ))}
        </div>
      ),
      accessor: 'status' as keyof BankStats,
    },
  ];
}
