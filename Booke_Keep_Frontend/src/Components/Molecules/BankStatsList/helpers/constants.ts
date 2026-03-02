import { ListingStatus, ListingStatusPayload, ButtonActions } from './enum';
import IMAGES from '../../../../Shared/Images';
import { STRINGS } from '../../../../Shared/Constants';

export const BANK_STATUS_TEXT = {
  [ListingStatusPayload.pending]: ListingStatus.Pending,
  [ListingStatusPayload.approved]: ListingStatus.Approved,
  [ListingStatusPayload.processing]: ListingStatus.Processing,
  [ListingStatusPayload.error]: 'Error',
  [ListingStatusPayload.duplicate]: 'Duplicate',
} as const;

export const BANK_STATUS_LIST = [
  ListingStatus.All,
  ListingStatus.Pending,
  ListingStatus.Approved,
  ListingStatus.Processing,
] as const;

export const DEFAULT_VALUE = '--';

export const ITEMS_PER_PAGE = 3;

// Mock images - replace with actual image imports when available
// const IMAGES = {
//   editIcon: '/src/Assets/icons/edit-icon.svg',
//   deleteIcon: '/src/Assets/icons/delete-icon.svg',
// };

export const actionButtons = [
  {
    key: ButtonActions.Edit,
    icon: IMAGES.editIcon,
    alt: 'edit-icon',
    className: 'invoice-list__action-button--edit',
  },
  {
    key: ButtonActions.Delete,
    icon: IMAGES.deleteIcon,
    alt: 'delete-icon',
    className: 'invoice-list__action-button--delete',
  },
  {
    key: ButtonActions.ExportToTally,
    icon: IMAGES.exportIcon,
    alt: 'export-icon',
    className: 'invoice-list__action-button--export',
  },
  {
    key: ButtonActions.ExportToLocal,
    icon: IMAGES.downloadIcon,
    alt: 'download-icon',
    className: 'invoice-list__action-button--download',
  },
];

export const ConfirmationPopupDefaultValue = {
  isOpen: false,
  title: STRINGS.EMPTY_STRING,
  type: null,
  data: {},
};

// export const DUMMY_BANK_DATA: BankStats[] = [
//   {
//     id: 1,
//     bankName: 'HDFC Bank',
//     createdAt: '2024-01-15T10:30:00Z',
//     balance: 1250000,
//     currency: 'INR',
//     status: ListingStatusPayload.approved,
//   },
//   {
//     id: 2,
//     bankName: 'State Bank of India',
//     createdAt: '2024-01-14T14:45:00Z',
//     balance: 890000,
//     currency: 'INR',
//     status: ListingStatusPayload.approved,
//   },
//   {
//     id: 3,
//     bankName: 'ICICI Bank',
//     createdAt: '2024-01-13T09:15:00Z',
//     balance: 2100000,
//     currency: 'INR',
//     status: ListingStatusPayload.processing,
//   },
//   {
//     id: 4,
//     bankName: 'Axis Bank',
//     createdAt: '2024-01-12T16:20:00Z',
//     balance: 750000,
//     currency: 'INR',
//     status: ListingStatusPayload.pending,
//   },
//   {
//     id: 5,
//     bankName: 'Kotak Mahindra Bank',
//     createdAt: '2024-01-11T11:30:00Z',
//     balance: 1650000,
//     currency: 'INR',
//     status: ListingStatusPayload.approved,
//   },
//   {
//     id: 6,
//     bankName: 'Punjab National Bank',
//     createdAt: '2024-01-10T13:45:00Z',
//     balance: 450000,
//     currency: 'INR',
//     status: ListingStatusPayload.error,
//   },
//   {
//     id: 7,
//     bankName: 'Bank of Baroda',
//     createdAt: '2024-01-09T08:30:00Z',
//     balance: 980000,
//     currency: 'INR',
//     status: ListingStatusPayload.approved,
//   },
//   {
//     id: 8,
//     bankName: 'Canara Bank',
//     createdAt: '2024-01-08T15:20:00Z',
//     balance: 620000,
//     currency: 'INR',
//     status: ListingStatusPayload.processing,
//   },
//   {
//     id: 9,
//     bankName: 'Union Bank of India',
//     createdAt: '2024-01-07T12:10:00Z',
//     balance: 380000,
//     currency: 'INR',
//     status: ListingStatusPayload.pending,
//   },
//   {
//     id: 10,
//     bankName: 'Bank of India',
//     createdAt: '2024-01-06T17:40:00Z',
//     balance: 520000,
//     currency: 'INR',
//     status: ListingStatusPayload.approved,
//   },
// ];
