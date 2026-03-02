export enum ListingStatus {
  Approved = 'Approved',
  Pending = 'Pending',
  Processing = 'Processing',
  All = 'All',
}

export enum ListingStatusPayload {
  pending = 0,
  approved = 1,
  processing = 2,
  error = 3,
  duplicate = 4,
}

export enum ButtonActions {
  ExportToTally = 'ExportToTally',
  ExportToLocal = 'ExportToLocal',
  Delete = 'Delete',
  Edit = 'Edit',
}
