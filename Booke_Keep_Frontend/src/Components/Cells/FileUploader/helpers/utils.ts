// fileUploaderHelpers.ts
import { NavigateFunction } from 'react-router-dom';
import { AppDispatch } from '../../../../Store';
import { setUploadedFiles as setUploadedFilesRedux } from '../../../../Store/Loader';
import { MESSAGES, ROUTES, UPLOAD_CONFIG } from '../../../../Shared/Constants';
import { NotifyFn } from '../../../../Hooks/useNotification';

export const handlePostUpload = (
  file: File,
  apiResponse: any,
  path: string | undefined,
  dispatch: AppDispatch,
  notify: NotifyFn,
  navigate: NavigateFunction,
  uploadData: string
) => {
  dispatch(
    setUploadedFilesRedux([
      {
        name: file.name,
        type: file.type,
        fileUrl: URL.createObjectURL(file),
        path,
        apiResponse,
      },
    ])
  );

  notify(MESSAGES.NOTIFICATION.UPLOADED_SUCCESSFULLY);
  navigate({
    pathname:
      uploadData === UPLOAD_CONFIG.BANK_STATEMENT
        ? ROUTES.BANK_STATS
        : ROUTES.LISTING,
  });
};

export const getNormalizedPath = (file: File): string => {
  const relativePath = (file as any).webkitRelativePath || file.name;
  return relativePath.startsWith('/')
    ? relativePath.substring(1)
    : relativePath;
};
