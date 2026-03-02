// hooks/useNotification.ts
import { toast, ToastOptions, TypeOptions } from 'react-toastify';
import { useCallback } from 'react';
import { firstLetterUpperCase } from '../Shared/functions';
import { TOAST_CONFIG } from '../Shared/Constants';
import { STATUS } from '../Shared/enum';

type NotifyOptions = {
  type?: TypeOptions; // "info" | "success" | "warning" | "error" | "default"
  options?: ToastOptions;
};
export type NotifyFn = (
  message: string,
  notifyOptions?: NotifyOptions,
  delay?: number
) => void;

const useNotification = () => {
  const notify = useCallback(
    (
      message: string,
      notifyOptions?: NotifyOptions,
      delay: number = TOAST_CONFIG.TIME_TO_SHOW
    ) => {
      const { type = STATUS.success, options } = notifyOptions || {};
      toast(firstLetterUpperCase(message), {
        type,
        ...options,
        autoClose: delay,
      });
    },
    []
  );

  return notify;
};

export default useNotification;
