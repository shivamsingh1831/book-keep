export type FileUploaderProps = {
  fileUrl?: string | null;
  file?: File | null;
  loading?: boolean;
  onRemove?: () => void;
  uploadData: string;
  bankName?: string;
  accept?: string;
};

export interface FileDetail {
  name: string;
  originalPath: string;
  zipPath: string;
  type: string;
  size: number;
}
