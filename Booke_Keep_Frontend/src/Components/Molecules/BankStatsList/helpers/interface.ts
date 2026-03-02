import { ListingStatusPayload } from './enum';

export interface BankStats {
  id: number;
  bankName: string;
  created_at: string;
  balance: number;
  currency?: string;
  create_at: string;
  createdAt: string;
  bank_name: string;
  status: ListingStatusPayload;
}

// export interface BankStats {
//   id: number;
//   bankName: string;
//   created_at: string;
//   balance: number;
//   currency?: string;
//   status: ListingStatusPayload;
// }
