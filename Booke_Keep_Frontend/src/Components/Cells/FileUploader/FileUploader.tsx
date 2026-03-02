// React or core framework imports
import React, { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import JSZip from 'jszip';
import { useDispatch, useSelector } from 'react-redux';

// Components
import useNotification from '../../../Hooks/useNotification';
import {
  BUTTON_TEXT,
  CONTENT_TYPE,
  FILE_TYPES,
  INPUT,
  INVOICE,
  MESSAGES,
  UPLOAD_CONFIG,
} from '../../../Shared/Constants';
import { isValidFileType } from '../../../Shared/functions';
import {
  useFileUploadMutation,
  useUploadBankStatementMutation,
} from '../../../Services/Api/module/fileApi';
import { getNormalizedPath, handlePostUpload } from './helpers/utils';
// import { FileUploaderProps, FileDetail } from './helpers/types';
import { FileUploaderProps } from './helpers/types';

// Styles
import './FileUploader.scss';
import IMAGES from '../../../Shared/Images';
import { RootState } from '../../../Store';

interface WebkitDataTransferItem extends DataTransferItem {
  webkitGetAsEntry: () => FileSystemEntry | null;
}

const FileUploader: React.FC<FileUploaderProps> = ({
  uploadData,
  bankName,
}) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const folderInputRef = useRef<HTMLInputElement>(null);

  const notify = useNotification();
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);

  const [uploadFile, { isLoading: isInvoiceApiLoading }] =
    useFileUploadMutation();
  const [uploadBankStatement, { isLoading: isBankStatementApiLoading }] =
    useUploadBankStatementMutation();

  const isApiLoading = isInvoiceApiLoading || isBankStatementApiLoading;
  const companyName =
    useSelector((state: RootState) => state.common.companyName) ?? '';

  const getFileFromEntry = (entry: any): Promise<File | null> => {
    return new Promise((resolve) => {
      entry.file((file: File) => {
        if (isValidFileType(file)) {
          const fullPath = entry.fullPath.startsWith('/')
            ? entry.fullPath.substring(1)
            : entry.fullPath;

          const fileWithPath = new File([file], file.name, {
            type: file.type,
            lastModified: file.lastModified,
          });

          // Object.defineProperty(fileWithPath, 'webkitRelativePath', {
          //   value: fullPath,
          //   writable: false,
          // });
          (fileWithPath as any).webkitRelativePath = fullPath;

          Object.defineProperty(fileWithPath, 'fullPath', {
            value: entry.fullPath,
            writable: false,
          });

          resolve(fileWithPath);
        } else {
          console.warn('Skipped invalid file:', file.name);
          resolve(null);
        }
      });
    });
  };

  const readAllDirectoryEntries = async (
    directoryEntry: any
  ): Promise<any[]> => {
    const reader = directoryEntry.createReader();
    let entries: any[] = [];
    let batch: any[];

    do {
      batch = await new Promise((resolve) => reader.readEntries(resolve));
      entries.push(...batch);
    } while (batch.length > 0);

    return entries;
  };

  // Function to recursively extract files from folders
  const extractFilesFromItems = async (
    items: DataTransferItemList
  ): Promise<File[]> => {
    const files: File[] = [];

    const processEntry = async (entry: FileSystemEntry): Promise<void> => {
      if (entry.isFile) {
        const file = await getFileFromEntry(entry);
        if (file) files.push(file);
      } else if (entry.isDirectory) {
        const entries = await readAllDirectoryEntries(entry);
        await Promise.all(entries.map(processEntry));
      }
    };

    const promises: Promise<void>[] = [];
    for (const item of items) {
      if (item.kind === 'file') {
        const webkitItem = item as WebkitDataTransferItem;
        const entry = webkitItem.webkitGetAsEntry?.();
        if (entry) {
          promises.push(processEntry(entry));
        }
      }
    }

    await Promise.all(promises);
    return files;
  }; //

  const uploadFileToApi = async (file: File, companyName: string) => {
    try {
      const formData = new FormData();
      formData.append('file', file);
      // formData.append('files', file);
      if (uploadData === UPLOAD_CONFIG.INVOICE) {
        formData.append('company', companyName || '');
        // formData.append('fileType', 'image');
        console.log("=== UPLOAD DEBUG ===");
        console.log("File name:", file.name);
        console.log("File type:", file.type);
        console.log("File size:", file.size);

        // formData.append(
        //   'fileType',
        //   file.type === CONTENT_TYPE.ZIP ? 'zip' : 'image'
        // );
        // eslint-disable-next-line no-restricted-syntax
        for (const pair of formData.entries()) {
          console.log(pair[0], pair[1]);
        }
        const response = await uploadFile(formData).unwrap();
        return response;
      }
      formData.append('bank_name', bankName || '');
      const response = await uploadBankStatement(formData).unwrap();
      return response;
    } catch (error: any) {
      // notify(`Upload failed: ${error?.message || 'Unknown error'}`, {
      //   type: 'error',
      // });
      notify(
        `Upload failed: ${
          error?.data?.message || error?.message || 'Unknown error'
        }`,
        { type: 'error' }
      );
      throw error;
    }
  };

  const handleFilesUpload = async (fileList: FileList | null) => {
    if (isUploading || isApiLoading) return;
    if (!fileList || fileList.length === 0) return;

    // change by ss
    if (fileList.length > 200) {
      notify('Too many files selected (Max 200)', { type: 'error' });
      return;
    }
    setIsUploading(true);

    try {
      let file;
      let path;
      let apiResponse;
      if (fileList.length === 1) {
        // SINGLE FILE - upload directly
        file = fileList[0];
        // path = getNormalizedPath(file);
        path = file.name;
        console.log('path : ', path);
        apiResponse = await uploadFileToApi(file, companyName);
      } else {
        // const zip = new JSZip();
        // const fileDetails: FileDetail[] = [];

        // Array.from(fileList).forEach((file) => {
        //   const cleanPath = getNormalizedPath(file);

        //   // Add file to zip with proper path
        //   zip.file(cleanPath, file);
        //   const fileWithRelativePath = file as File & {
        //     webkitRelativePath?: string;
        //   };
        //   fileDetails.push({
        //     name: file.name,
        //     originalPath: fileWithRelativePath.webkitRelativePath || '',
        //     zipPath: cleanPath,
        //     type: file.type,
        //     size: file.size,
        //   });
        // });
        // const zipBlob = await zip.generateAsync({ type: CONTENT_TYPE.BLOB });
        // file = new File([zipBlob], CONTENT_TYPE.FILE_UPLOAD, {
        //   type: CONTENT_TYPE.ZIP,
        // });

        // apiResponse = await uploadFileToApi(file, companyName);
        // Chnage below not required
        // const zip = new JSZip();
        // const fileDetails: FileDetail[] = [];
        // Array.from(fileList).forEach((file) => {
        //   const cleanPath = getNormalizedPath(file);
        //   zip.file(cleanPath, file);
        // });
        // const zipBlob = await zip.generateAsync({ type: CONTENT_TYPE.BLOB });
        // file = new File([zipBlob], CONTENT_TYPE.FILE_UPLOAD, {
        //   type: CONTENT_TYPE.ZIP,
        // });
        // path = CONTENT_TYPE.FILE_UPLOAD; // FIX
        // apiResponse = await uploadFileToApi(file, companyName);
        const zip = new JSZip();
        Array.from(fileList).forEach((file) => {
          const cleanPath = getNormalizedPath(file);
          zip.file(cleanPath, file);
        });
        const zipBlob = await zip.generateAsync({ type: CONTENT_TYPE.BLOB });
        // file = new File([zipBlob], CONTENT_TYPE.FILE_UPLOAD, {
        //   type: CONTENT_TYPE.ZIP,
        // });
        file = new File([zipBlob], 'upload.zip', {
          type: CONTENT_TYPE.ZIP,
        });
        // path = CONTENT_TYPE.FILE_UPLOAD; // ✅ FIX
        path = file.name;
        apiResponse = await uploadFileToApi(file, companyName);
      }

      handlePostUpload(
        file,
        apiResponse,
        path,
        dispatch,
        notify,
        navigate,
        uploadData
      );
    } catch (error: any) {
      // notify(MESSAGES.NOTIFICATION.UPLOAD_FAILED, { type: 'error' });
      notify(
        error?.data?.message ||
          error?.message ||
          MESSAGES.NOTIFICATION.UPLOAD_FAILED,
        { type: 'error' }
      );
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = async (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);

    const { files, items } = e.dataTransfer;

    if (items && items.length > 0) {
      try {
        const extractedFiles = await extractFilesFromItems(items);

        // if (extractedFiles.length > 0) {
        //   // Create a proper FileList-like object with indexed properties
        //   const fileListLike = Object.assign(
        //     Array.from({ length: extractedFiles.length }), // Create array-like base
        //     {
        //       length: extractedFiles.length,
        //       item: (index: number) => extractedFiles[index] || null,
        //       *[Symbol.iterator]() {
        //         for (const file of extractedFiles) {
        //           yield file;
        //         }
        //       },
        //     }
        //   );

        //   // Assign files to indexed properties
        //   extractedFiles.forEach((file, index) => {
        //     (fileListLike as FileList)[index] = file;
        //   });

        //   await handleFilesUpload(fileListLike as FileList);
        // } else {
        //   await handleFilesUpload(files);
        // }
        if (extractedFiles.length > 0) {
          const dataTransfer = new DataTransfer();
          extractedFiles.forEach((file) => {
            dataTransfer.items.add(file);
          });
          await handleFilesUpload(dataTransfer.files);
        } else {
          await handleFilesUpload(files);
        }
      } catch (err) {
        await handleFilesUpload(files);
      }
    } else {
      await handleFilesUpload(files);
    }
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    // setIsDragging(false);
    if (!e.currentTarget.contains(e.relatedTarget as Node)) {
      setIsDragging(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target?.files?.[0];

    if (uploadData === UPLOAD_CONFIG.BANK_STATEMENT) {
      if (file?.type === FILE_TYPES.APPLICATION_PDF)
        handleFilesUpload(e.target.files);
      else
        notify(MESSAGES.NOTIFICATION.FILE_TYPE_NOT_ALLOWED, { type: 'error' });
    } else handleFilesUpload(e.target.files);

    if (e.target.value) {
      e.target.value = '';
    }
  };

  const handleFileClick = () => {
    if (fileInputRef.current && !isUploading && !isApiLoading) {
      fileInputRef.current.value = '';
      fileInputRef.current.click();
    }
  };

  const handleFileInputClick = (
    event: React.MouseEvent<HTMLButtonElement, MouseEvent>
  ) => {
    event.stopPropagation();
    if (fileInputRef.current && !isUploading && !isApiLoading) {
      fileInputRef.current.click();
    }
  };

  const handleFolderInputClick = (
    event: React.MouseEvent<HTMLButtonElement, MouseEvent>
  ) => {
    event.stopPropagation();
    if (folderInputRef.current && !isUploading && !isApiLoading) {
      folderInputRef.current.click();
    }
  };

  return (
    <div className="file-uploader">
      <div
        className={`dropzone ${isDragging ? 'dragging' : ''} ${
          isUploading || isApiLoading ? 'uploading' : ''
        }`}
        onClick={handleFileClick}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
      >
        <span>
          <img src={IMAGES.uploadIcon} alt="upload-icon" />
        </span>
        <p>
          {isUploading || isApiLoading
            ? 'Uploading...'
            : INVOICE.SELECT_FILE_FOLDER}
        </p>
        <div className="d-flex uploaded-btn">
          <button
            type="button"
            className="btn btn-primary-outline file-upload-btn"
            onClick={handleFileInputClick}
          >
            <img src={IMAGES.FileIcon2} alt="Upload File" />
            {BUTTON_TEXT.FILE}
          </button>
          {uploadData === 'invoice' && (
            <button
              type="button"
              className="btn btn-primary-outline file-upload-btn"
              onClick={handleFolderInputClick}
            >
              <img src={IMAGES.FolderIcon} alt="Upload Folder" />
              {BUTTON_TEXT.FOLDER}
            </button>
          )}
        </div>
      </div>

      <input
        type="file"
        accept={
          uploadData === UPLOAD_CONFIG.INVOICE
            ? INPUT.INPUT_REGEX.FILE
            : INPUT.INPUT_REGEX.PDF
        }
        ref={fileInputRef}
        onChange={handleFileChange}
        style={{ display: 'none' }}
        multiple
        disabled={isUploading || isApiLoading}
      />

      <input
        ref={folderInputRef}
        type="file"
        style={{ display: 'none' }}
        {...({ webkitdirectory: '' } as object)}
        multiple
        onChange={handleFileChange}
        disabled={isUploading || isApiLoading}
      />
    </div>
  );
};

export default FileUploader;
