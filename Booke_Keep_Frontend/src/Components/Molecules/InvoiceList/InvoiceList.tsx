/* eslint-disable no-case-declarations */
// Library
import React, { useCallback, useEffect, useMemo, useState } from 'react';
import ReactPaginate from 'react-paginate';
import { useSelector } from 'react-redux';
import { useLocation, useNavigate } from 'react-router-dom';
import { useSocket } from '../../Cells/Socket/SocketContext';

// Hooks
import useNotification from '../../../Hooks/useNotification';

// Services
import {
  CommonErrorResponse,
  CRUDRequest,
} from '../../../Services/Api/Constants';
import { useFetchTallyDataMutation } from '../../../Services/Api/module/auth';
import {
  useDeleteInvoiceMutation,
  useExportToLocalMutation,
  useExportToTallyMutation,
  useGetAllInvoiceQuery,
} from '../../../Services/Api/module/fileApi';

// Constants
import {
  BUTTON_TEXT,
  KEY,
  MESSAGES,
  MODAL_MESSAGES,
  ROUTES,
  STRINGS,
  TOAST_CONFIG,
} from '../../../Shared/Constants';
import { STATUS } from '../../../Shared/enum';
import { RootState } from '../../../Store';
import {
  actionButtons,
  ConfirmationPopupDefaultValue,
  filterTabs,
} from './helpers/constants';
import {
  ButtonActions,
  ListingStatus,
  ListingStatusPayload,
} from './helpers/enum';

// Utils
import { formatCurrency } from '../../../Shared/functions';
import {
  analyzeTallyResponse,
  generateStatusPayload,
  getInvoiceTableColumns,
} from './helpers/utils';
import { SocketFile } from '../../../Store/Common';

// Components
import HistoryPage from '../../../Pages/HistoryPage';
import RetryButton from '../../Atoms/RetryButton';
import CommonModal from '../CommonModal';
import { CustomTable } from '../CustomTable';

// Interfaces
import { SortDirections } from '../CustomTable/helpers/interface';
import { Invoice } from './helpers/interface';

// Styles
import './InvoiceList.scss';

export interface StatusType {
  APPROVED: 'Approved';
  PENDING: 'Pending';
}
interface PopupType {
  isOpen: boolean;
  title: string;
  type: ButtonActions | null;
  data: {
    invoiceId?: number;
    invoiceIds?: number[];
    companyName?: string | null;
  };
}
const filterList = [
  ListingStatus.All,
  ListingStatus.Pending,
  ListingStatus.Approved,
];

const ITEMS_PER_PAGE = 10;

const InvoiceList: React.FC = () => {
  const socket = useSocket();
  const location = useLocation();

  const navigate = useNavigate();
  const [deleteInvoice] = useDeleteInvoiceMutation();
  const [exportToTally, { isLoading: isLoadingExportToTally }] =
    useExportToTallyMutation();
  const [exportToLocal, { isLoading: isLoadingExportToLocal }] =
    useExportToLocalMutation();

  const notify = useNotification();
  const [filterStatus, setFilterStatus] = useState<ListingStatus>(
    ListingStatus.All
  );
  const [searchValue, setSearchValue] = useState<string>('');
  const [searchParam, setSearchParam] = useState<string>('');
  const [showClear, setShowClear] = useState<boolean>(false);
  const [sortKey, setSortKey] = useState<keyof Invoice | null>(null);
  const [sortDirection, setSortDirection] = useState<SortDirections | null>(
    SortDirections.ASC
  );
  const [currentPage, setCurrentPage] = useState(0);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [selectedApprovedIds, setSelectedApprovedIds] = useState<number[]>([]);

  const [confirmationModal, setConfirmationModal] = useState<PopupType>(
    ConfirmationPopupDefaultValue
  );

  const [logsModal, setLogsModal] = useState<boolean>(false);

  const [uploadedListItems, setUploadedListItems] = useState<SocketFile[]>([]);
  // console.log('uploaded list items : ', uploadedListItems);
  const [fetchTallyData] = useFetchTallyDataMutation();
  const companyName = useSelector(
    (state: RootState) => state.common.companyName
  );

  const ip = useSelector((state: RootState) => state.common.ip);
  const port = useSelector((state: RootState) => state.common.portNo);
  const {
    data,
    isError: isAllInvoiceError,
    refetch,
  } = useGetAllInvoiceQuery(
    {
      page: currentPage + 1,
      limit: ITEMS_PER_PAGE,
      sortKey,
      sortDirection,
      status: generateStatusPayload(filterStatus),
      search: String(searchParam),
      company: companyName,
    },
    { refetchOnMountOrArgChange: true }
  );
  console.log('data from invoiceList: ', data);
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const status = params.get('status') as ListingStatus;
    const search = params.get('search');
    const page = params.get('page');
    if (status && Object.values(ListingStatus).includes(status)) {
      setFilterStatus(status);
    } else {
      setFilterStatus(ListingStatus.All);
    }
    if (search) {
      setSearchValue(search);
      setSearchParam(search);
      setShowClear(true);
    } else {
      setSearchValue('');
      setSearchParam('');
      setShowClear(false);
    }
    if (page && !Number.isNaN(Number(page)) && Number(page) >= 0) {
      setCurrentPage(Number(page) - 1);
    } else {
      setCurrentPage(0);
    }
  }, [location.search]);

  const handleEdit = useCallback(
    (invoiceId: number) => {
      const params = new URLSearchParams();
      if (filterStatus && filterStatus !== ListingStatus.All) {
        params.set('status', filterStatus);
      }
      if (searchParam) {
        params.set('search', searchParam);
      }
      if (currentPage !== undefined) {
        params.set('page', String(currentPage + 1));
      }
      if (sortKey !== undefined) {
        params.set('sortKey', String(sortKey));
      }
      if (sortDirection !== undefined) {
        params.set('sortDirection', String(sortDirection));
      }

      const queryString = params.toString();
      const path = `${ROUTES.EDIT}/${invoiceId}`;
      const fullPath = queryString ? `${path}?${queryString}` : path;

      navigate(fullPath);
    },
    [navigate, filterStatus, searchParam, currentPage, sortDirection, sortKey]
  );

  const handleDelete = useCallback((id: number, action: ButtonActions) => {
    setConfirmationModal({
      isOpen: true,
      title: MODAL_MESSAGES.DELETE_CONFIRMATION,
      type: action,
      data: {
        invoiceId: id,
      },
    });
  }, []);

  const handleExport = useCallback(
    (id: number, action: ButtonActions) => {
      setConfirmationModal({
        isOpen: true,
        title: MODAL_MESSAGES.EXPORT_CONFIRMATION,
        type: action,
        data: {
          invoiceId: id,
          companyName,
        },
      });
    },
    [companyName]
  );

  const handleDownload = useCallback((id: number, action: ButtonActions) => {
    setConfirmationModal({
      isOpen: true,
      title: MODAL_MESSAGES.DOWNLOAD_CONFIRMATION,
      type: action,
      data: {
        invoiceId: id,
      },
    });
  }, []);

  const handleListAction = useCallback(
    (action: ButtonActions, id: number) => {
      switch (action) {
        case ButtonActions.Edit:
          return handleEdit(id);
        case ButtonActions.Delete:
          return handleDelete(id, action);
        case ButtonActions.ExportToTally:
          return handleExport(id, action);
        case ButtonActions.ExportToLocal:
          return handleDownload(id, action);
        default:
          return null;
      }
    },
    [handleEdit, handleExport, handleDelete, handleDownload]
  );

  const handleActionBtnDisablity = (action: ButtonActions, status: number) => {
    if (
      status === ListingStatusPayload.processing &&
      action !== ButtonActions.Delete
    ) {
      return true;
    }
    if (action === ButtonActions.ExportToTally) {
      return status === ListingStatusPayload.pending;
    }
    return false;
  };

  const handleSelectAll = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      if (e.target.checked) {
        const allIds = data?.data?.map((invoice: Invoice) => invoice.id) || [];
        const approvedIds =
          data?.data
            ?.filter(
              (invoice: Invoice) =>
                invoice.status === ListingStatusPayload.approved
            )
            .map((invoice: Invoice) => invoice.id) || [];
        setSelectedIds(allIds);
        setSelectedApprovedIds(approvedIds);
      } else {
        setSelectedIds([]);
        setSelectedApprovedIds([]);
      }
    },
    [data?.data]
  );

  const handleCheckboxChange = useCallback(
    (id: number) => {
      const invoice = data?.data?.find((inv: Invoice) => inv.id === id);
      const isApproved = invoice?.status === ListingStatusPayload.approved;

      // Toggle selectedIds
      setSelectedIds((prev) =>
        prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
      );

      // Toggle selectedApprovedIds without nested ternary
      setSelectedApprovedIds((prev) => {
        const isAlreadySelected = prev.includes(id);

        if (isAlreadySelected) {
          return prev.filter((i) => i !== id);
        }

        if (isApproved) {
          return [...prev, id];
        }

        return prev;
      });
    },
    [data?.data]
  );

  const handleHeaderActions = (actionType: ButtonActions) => {
    switch (actionType) {
      case ButtonActions.Delete:
        if (selectedIds.length > 0) {
          setConfirmationModal({
            isOpen: true,
            title: MODAL_MESSAGES.DELETE_ALL_CONFIRMATION,
            type: actionType,
            data: {
              invoiceIds: selectedIds,
            },
          });
        }
        break;
      case ButtonActions.ExportToTally:
        if (
          selectedIds.length === 0 ||
          selectedApprovedIds.length !== selectedIds.length
        ) {
          notify('Only approved invoices can be exported', {
            type: STATUS.error,
          });
          return;
        }
        setConfirmationModal({
          isOpen: true,
          title: selectedIds?.length
            ? MODAL_MESSAGES.EXPORT_SELECTED_APPROVED_CONFIRMATION
            : MODAL_MESSAGES.EXPORT_ALL_APPROVED_CONFIRMATION,
          type: actionType,
          data: {
            invoiceIds: selectedApprovedIds,
          },
        });
        break;
      case ButtonActions.ExportToLocal:
        setConfirmationModal({
          isOpen: true,
          title: selectedIds?.length
            ? MODAL_MESSAGES.EXPORT_SELECTED_APPROVED_TO_LOCAL_CONFIRMATION
            : MODAL_MESSAGES.EXPORT_ALL_APPROVED_TO_LOCAL_CONFIRMATION,
          type: actionType,
          data: {
            invoiceIds: selectedIds,
          },
        });
        break;
      default:
        setConfirmationModal(ConfirmationPopupDefaultValue);
    }
  };
  const getStatusText = useCallback((status: ListingStatusPayload): string => {
    switch (status) {
      case ListingStatusPayload.approved:
        return ListingStatus.Approved;
      case ListingStatusPayload.pending:
        return ListingStatus.Pending;
      case ListingStatusPayload.processing:
        return ListingStatus.Processing;
      default:
        return STRINGS.EMPTY_STRING;
    }
  }, []);

  const getStatusClass = useCallback(
    (status: ListingStatusPayload): string => {
      return `status-badge status-${getStatusText(status).toLowerCase()}`;
    },
    [getStatusText]
  );

  const updateUrl = useCallback(
    (newParams: {
      status: ListingStatus;
      search: string;
      page: number;
      sortKey: keyof Invoice | null;
      sortDirection: SortDirections | null;
    }) => {
      const params = new URLSearchParams();
      if (newParams.status && newParams.status !== ListingStatus.All) {
        params.set('status', newParams.status);
      }
      if (newParams.search) {
        params.set('search', newParams.search);
      }
      if (newParams.page !== undefined) {
        params.set('page', String(newParams.page + 1));
      }
      if (newParams.sortKey !== undefined) {
        params.set('sortKey', String(newParams.sortKey));
      }
      if (newParams.sortDirection !== undefined) {
        params.set('sortDirection', String(newParams.sortDirection));
      }

      const queryString = params.toString();
      const path = location.pathname;
      const fullPath = queryString ? `${path}?${queryString}` : path;

      navigate(fullPath, { replace: true });
    },
    [navigate, location.pathname]
  );

  const handlePageChange = (selectedItem: { selected: number }) => {
    const newPage = selectedItem.selected;
    setCurrentPage(selectedItem.selected);
    updateUrl({
      page: newPage,
      search: searchParam,
      status: filterStatus,
      sortKey,
      sortDirection,
    });
  };

  const handleSearch = (value: string) => {
    const shouldShowClear = Boolean(value && value !== searchParam);
    const newPage = 0;
    if (shouldShowClear) {
      setSearchParam(value);
      setShowClear(true);
      setCurrentPage(newPage);
      updateUrl({
        status: filterStatus,
        search: value,
        page: newPage,
        sortKey,
        sortDirection,
      });
    } else {
      setSearchParam(STRINGS.EMPTY_STRING);
      setSearchValue(STRINGS.EMPTY_STRING);
      setShowClear(false);
      setCurrentPage(newPage);
      updateUrl({
        status: filterStatus,
        search: STRINGS.EMPTY_STRING,
        page: newPage,
        sortKey,
        sortDirection,
      });
    }
  };

  const onRetry = () => {
    refetch();
  };

  const handleDeleteInvoices = async (
    invoiceId?: number,
    invoiceIds?: number[]
  ) => {
    await deleteInvoice({ invoiceId, invoiceIds }).unwrap();
    const updatedSocketFiles = uploadedListItems
      .map((fileArray) => {
        if (Array.isArray(fileArray)) {
          if (invoiceId) {
            return fileArray.filter((file) => file.id !== invoiceId);
          }
          if (invoiceIds && invoiceIds.length > 0) {
            return fileArray.filter((file) => !invoiceIds.includes(file.id));
          }
          return fileArray;
        }
        return fileArray;
      })
      .filter((fileArray) => Array.isArray(fileArray) && fileArray.length > 0);
    setUploadedListItems(updatedSocketFiles as SocketFile[]);
    setSelectedIds([]);
    notify(MESSAGES.NOTIFICATION.INVOICE_DELETED_SUCCESSFULLY);
    refetch();
  };

  const handleExportToTally = async (
    invoiceId?: number,
    invoiceIds?: number[],
    companyNameParam?: string | null
  ) => {
    try {
      const payload: CRUDRequest = { companyName: companyNameParam };
      if (invoiceIds && invoiceIds.length > 0) {
        payload.invoiceIds = invoiceIds;
        // change by ss
        // payload.invoiceId = invoiceIds?.[0];
      } else if (invoiceId) {
        payload.invoiceId = invoiceId;
      } else {
        notify(MESSAGES.NOTIFICATION.NO_INVOICE_SELECTED, {
          type: STATUS.error,
        });
        return;
      }
      const exportResponse = await exportToTally(payload).unwrap();

      let finalTallyResponse: string | null = null;
      Object.values(exportResponse?.steps || {}).forEach((step) => {
        const typedStep = step as Record<string, string>;
        Object.values(typedStep).forEach(async (xmlString) => {
          try {
            const tallyResponse = await fetchTallyData({
              ip,
              port,
              step: xmlString,
            }).unwrap();
            finalTallyResponse = tallyResponse;
          } catch (err) {
            console.error(err);
          }
        });
      });

      if (finalTallyResponse) {
        const result = analyzeTallyResponse(finalTallyResponse);

        if (result.hasError) {
          notify(
            `Tally Error: ${result.lineError ?? result.exception ?? MESSAGES.NOTIFICATION.UNKNOWN_ERROR}`,
            {
              type: STATUS.error,
            }
          );
        } else if (result.created > 0) {
          notify(MESSAGES.NOTIFICATION.INVOICE_ADDED);
        } else if (result.altered > 0) {
          notify(MESSAGES.NOTIFICATION.INVOICE_UPDATED);
        } else {
          notify(MESSAGES.NOTIFICATION.INVOICE_PROCESSED, {
            type: STATUS.warning,
          });
        }
      }
    } catch (error: unknown) {
      const errorData = error as CommonErrorResponse &
        Error & { error: string };
      const tallyErrorMessage =
        errorData?.data?.message ||
        errorData?.error ||
        errorData?.message ||
        MESSAGES.NOTIFICATION.INVOICE_EXPORT_TO_TALLY_FAILED;

      notify(tallyErrorMessage, { type: STATUS.error });
    }
  };

  const handleExportToLocal = async (
    invoiceId?: number,
    invoiceIds?: number[]
  ) => {
    try {
      const localDownloadResponse = await exportToLocal({
        invoiceId,
        invoiceIds,
      }).unwrap();

      await Promise.all(
        localDownloadResponse?.map(
          async (invoice: { downloadUrl: string; invoiceId: string }) => {
            try {
              const response = await fetch(invoice.downloadUrl);
              const blob = await response.blob();
              const url = window.URL.createObjectURL(blob);

              const link = document.createElement('a');
              link.href = url;
              link.download = `invoice_${invoice.invoiceId}.json`;
              document.body.appendChild(link);
              link.click();
              document.body.removeChild(link);
              window.URL.revokeObjectURL(url);
            } catch {
              notify(
                `${MESSAGES.NOTIFICATION.FILE_TYPE_NOT_ALLOWED} ${invoice.invoiceId}`,
                {
                  type: STATUS.error,
                }
              );
            }
          }
        ) || []
      );

      notify(MESSAGES.NOTIFICATION.INVOICE_EXPORTED_TO_LOCAL_SUCCESSFULLY);
    } catch {
      notify(MESSAGES.NOTIFICATION.FAILED_TO_DOWNLOAD, {
        type: STATUS.error,
      });
    }
  };

  const resetStateAfterSuccess = () => {
    setSelectedIds([]);
    setSelectedApprovedIds([]);
    setCurrentPage(0);
    setConfirmationModal(ConfirmationPopupDefaultValue);
  };

  const onModalOk = async () => {
    try {
      const { type, data: modalData } = confirmationModal;

      if (!modalData?.invoiceId && !modalData?.invoiceIds?.length) return;

      switch (type) {
        case ButtonActions.Delete:
          await handleDeleteInvoices(modalData.invoiceId, modalData.invoiceIds);
          break;

        case ButtonActions.ExportToTally:
          await handleExportToTally(
            modalData.invoiceId,
            modalData.invoiceIds,
            companyName
          );
          break;

        case ButtonActions.ExportToLocal:
          await handleExportToLocal(modalData.invoiceId, modalData.invoiceIds);
          break;

        default:
          setConfirmationModal(ConfirmationPopupDefaultValue);
          return;
      }

      resetStateAfterSuccess();
    } catch (error) {
      const errorObj = error as CommonErrorResponse;
      notify(errorObj.data.message, { type: STATUS.error });
    }
  };

  const onModalClose = () => {
    setConfirmationModal(ConfirmationPopupDefaultValue);
  };

  const showingTheListItemCounter = () => {
    const startIndex = currentPage * ITEMS_PER_PAGE + 1;
    const endIndex = Math.min(
      (currentPage + 1) * ITEMS_PER_PAGE,
      data?.total || 0
    );
    return `${startIndex}-${endIndex} of ${data?.total}`;
  };

  function getFilterStatusClass(currentStatus: string, targetStatus: string) {
    if (currentStatus === targetStatus) {
      return `active ${currentStatus}`;
    }
    return STRINGS.EMPTY_STRING;
  }

  const handleSort = (
    sortingKey: keyof Invoice,
    sortingdirection: SortDirections
  ) => {
    setSortKey(sortingKey);
    setSortDirection(sortingdirection);
    const newPage = 0;
    setCurrentPage(newPage);
    updateUrl({
      page: newPage,
      search: searchParam,
      status: filterStatus,
      sortKey,
      sortDirection,
    });
  };

  const isAllSelected: boolean =
    data?.data?.length > 0 &&
    selectedIds.length === data?.data?.length &&
    data?.data?.find((invoice: Invoice) => selectedIds.includes(invoice.id)) !==
      undefined;

  const columns = useMemo(
    () =>
      getInvoiceTableColumns({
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
        getSocketFiles: uploadedListItems,
      }),
    [
      getStatusClass,
      getStatusText,
      handleCheckboxChange,
      handleListAction,
      handleSelectAll,
      isAllSelected,
      selectedIds,
      uploadedListItems,
    ]
  );

  const onSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const searchText = e.target.value;
    setSearchValue(searchText);
    setShowClear(false);
    if (!searchText && searchParam) {
      handleSearch(searchText);
    }
  };

  const onEnterPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === KEY.ENTER) {
      handleSearch(searchValue);
    }
  };

  const combinedData = useMemo(() => {
    const apiItems = data?.data ?? [];
    // console.log('api_items : ', apiItems);
    const combinedMap = new Map<number | string, Invoice>();

    // Insert API items into the map
    apiItems.forEach((item: Invoice) => {
      combinedMap.set(item.id, item);
    });

    // Merge socket updates into the map
    uploadedListItems.forEach((item: SocketFile) => {
      const existing = combinedMap.get(item.id);
      if (existing) {
        combinedMap.set(item.id, { ...existing, ...item });
      }
    });

    // Filter out errored items
    // change by ss
    // const returnedValue = Array.from(combinedMap.values()).filter(
    //   (item) => item.status !== ListingStatusPayload.error
    // );
    const returnedValue = Array.from(combinedMap.values()).filter(
      (item) =>
        item.status !== ListingStatusPayload.error &&
        item.status !== ListingStatusPayload.duplicate
    );
    // console.log('last combinedData : ', combinedData);
    return returnedValue;
  }, [data?.data, uploadedListItems]);

  useEffect(() => {
    if (!socket) return undefined;

    const handleStatusUpdate = (updatedInvoices: SocketFile[]) => {
      if (!Array.isArray(updatedInvoices) || updatedInvoices.length === 0)
        return;

      // change by me
      console.log(
        'updatedInvoices from InvoiceList socket : ',
        updatedInvoices
      );

      const errorMessages = updatedInvoices
        .filter(
          (invoice) =>
            invoice.status === ListingStatusPayload.error ||
            invoice.status === ListingStatusPayload.duplicate
        )
        .map((invoice) => {
          if (invoice.status === ListingStatusPayload.duplicate) {
            return MESSAGES.NOTIFICATION.INVOICE_DUPLICATE_ERROR(
              invoice.id.toString() ?? ''
            );
          }
          return MESSAGES.NOTIFICATION.INVOICE_PROCESSING_ERROR(
            invoice.fileName ?? ''
          );
        });

      errorMessages.forEach((msg) =>
        notify(
          msg,
          { type: STATUS.error },
          TOAST_CONFIG.TIME_TO_SHOW_WITH_DELAY
        )
      );

      // change by ss
      // setUploadedListItems((prev) => [...prev, ...updatedInvoices]);
      setUploadedListItems((prev) => {
        // const map = new Map(prev.map((i) => [i.id, i]));
        // updatedInvoices.forEach((update) => {
        //   const existing = map.get(update.id);
        //   // If already error → ignore processing updates
        //   if (
        //     existing?.status === ListingStatusPayload.error &&
        //     update.status === ListingStatusPayload.processing
        //   ) {
        //     return;
        //   }
        //   map.set(update.id, update);
        // });
        // return Array.from(map.values());
        const map = new Map(prev.map((i) => [i.id, i]));
        updatedInvoices.forEach((update) => {
          // Remove duplicates completely
          if (update.status === ListingStatusPayload.duplicate) {
            map.delete(update.id);
            return;
          }
          const existing = map.get(update.id);
          if (
            existing?.status === ListingStatusPayload.error &&
            update.status === ListingStatusPayload.processing
          ) {
            return;
          }
          map.set(update.id, update);
        });
        return Array.from(map.values());
      });

      // if (errorMessages.length) {
      //   refetch();
      // }
    };

    socket.on('status_update', handleStatusUpdate);

    return () => {
      socket.off('status_update', handleStatusUpdate);
    };
  }, [notify, socket]);

  if (isAllInvoiceError) return <RetryButton onClick={onRetry} />;

  return (
    <div className="invoice-list">
      <div className="invoice-list__header">
        <h1 className="invoice-list__title">{STRINGS.INVOICES}</h1>

        {logsModal && <HistoryPage onClose={() => setLogsModal(false)} />}

        <div className="hdrright-actions">
          <div className="logs-details">
            <button
              className="view-logs-btn"
              onClick={() => {
                setLogsModal(true);
              }}
            >
              View Logs
            </button>
          </div>

          <div className="search-bx">
            <input
              type="text"
              alt="search"
              placeholder="Search"
              value={searchValue}
              className="search-field"
              onChange={onSearchChange}
              onKeyDown={onEnterPress}
            />
            <button
              className="saerch-btn"
              onClick={() => handleSearch(searchValue)}
            >
              {showClear ? BUTTON_TEXT.CLEAR : BUTTON_TEXT.SEARCH}
            </button>
          </div>
          <div className="invoice-list__filters">
            {filterList.map((status) => (
              <button
                key={status}
                className={`filter-btn ${getFilterStatusClass(status, filterStatus)}`}
                onClick={() => {
                  const newStatus = status;
                  const newPage = 0;
                  setFilterStatus(newStatus);
                  setCurrentPage(newPage);
                  updateUrl({
                    status: newStatus,
                    search: searchParam,
                    page: newPage,
                    sortKey,
                    sortDirection,
                  });
                }}
                type="button"
              >
                {status}
              </button>
            ))}
          </div>
          <div className="download-btns">
            {filterTabs(selectedIds, selectedApprovedIds).map(
              ({ className, icon, alt, label, disabled, actionType }) => (
                <button
                  key={label}
                  type="button"
                  className={`${className}`}
                  disabled={disabled}
                  onClick={() => handleHeaderActions(actionType)}
                >
                  <span className="btn-icon">
                    <img src={icon} alt={alt} />
                  </span>
                  {label}
                </button>
              )
            )}
          </div>
        </div>
      </div>

      <CustomTable
        columns={columns}
        data={combinedData}
        rowKey={(row: Invoice) => row.id}
        handleSort={handleSort}
        checkLoaderCondition={(row, accessor) =>
          row?.status === 2 && !row?.[accessor as keyof Invoice]
        }
      />

      {data?.total > ITEMS_PER_PAGE && (
        <div className="listing-pagination">
          <div className="page-show">
            <span>
              Showing <strong>{showingTheListItemCounter()}</strong>
            </span>
          </div>
          <ReactPaginate
            previousLabel="Prev"
            nextLabel="Next"
            pageCount={Math.ceil((data?.total ?? 0) / ITEMS_PER_PAGE)}
            onPageChange={handlePageChange}
            containerClassName="pagination"
            activeClassName="active"
            pageRangeDisplayed={3}
            marginPagesDisplayed={1}
            forcePage={currentPage}
          />
        </div>
      )}

      <CommonModal
        isOpen={confirmationModal.isOpen}
        onRequestClose={onModalClose}
        onOk={onModalOk}
        disbableOk={isLoadingExportToTally || isLoadingExportToLocal}
        message={confirmationModal.title}
      />
    </div>
  );
};

export default InvoiceList;
