export type ColumnConfig = {
  title: string;
  width: number;
  type: 'numeric' | 'text';
  mask?: string;
  validate?: (value: any) => boolean;
  readOnly?: boolean;
};