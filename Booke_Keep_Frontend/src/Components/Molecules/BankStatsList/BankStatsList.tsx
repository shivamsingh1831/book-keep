// import React, { useMemo, useState, useCallback } from 'react';
// import ReactPaginate from 'react-paginate';
// import { formatCurrency } from '../../../Shared/functions';
// import { CustomTable } from '../CustomTable';
// import { SortDirections } from '../CustomTable/helpers/interface';
// import { BUTTON_TEXT, KEY } from '../../../Shared/Constants';
// import {
//   BankStats,
//   BANK_STATUS_TEXT,
//   BANK_STATUS_LIST,
//   getBankStatsTableColumns,
//   actionButtons,
//   ButtonActions,
//   ITEMS_PER_PAGE,
//   ListingStatus,
//   ListingStatusPayload,
// } from './helpers';
// import { useGetAllBankListQuery } from '../../../Services/Api/module/bankApi';

// export default function BankStatsList() {
//   const [sortKey, setSortKey] = useState<keyof BankStats | null>(null);
//   const [sortDirection, setSortDirection] = useState<SortDirections | null>(
//     SortDirections.ASC
//   );
//   const [selectedIds, setSelectedIds] = useState<number[]>([]);
//   const [filterStatus, setFilterStatus] = useState<ListingStatus>(
//     ListingStatus.All
//   );
//   const [searchValue, setSearchValue] = useState<string>('');
//   const [searchParam, setSearchParam] = useState<string>('');
//   const [showClear, setShowClear] = useState<boolean>(false);
//   const [currentPage, setCurrentPage] = useState(0);
//   const { data } = useGetAllBankListQuery(
//     {
//       page: currentPage + 1,
//       limit: ITEMS_PER_PAGE,
//       sortKey,
//       sortDirection,
//       search: String(searchParam),
//     },
//     { refetchOnMountOrArgChange: true }
//   );
//   console.log('bank data from api', data);

//   const handleSort = (
//     sortingKey: keyof BankStats,
//     sortingDirection: SortDirections
//   ) => {
//     console.log('sorting', sortingKey, sortingDirection);

//     setSortKey(sortingKey);
//     setSortDirection(sortingDirection);
//   };

//   // Get API data and transform with dummy values
//   const apiData = data?.data || [];

//   // Transform API data to include dummy balance and status
//   const transformedData = useMemo(() => {
//     return apiData.map((bank: any, index: number) => ({
//       ...bank,
//       balance: Math.floor(Math.random() * 10000000) + 100000, // Random balance between 100k and 10M
//       currency: 'INR',
//       status: [
//         ListingStatusPayload.pending,
//         ListingStatusPayload.approved,
//         ListingStatusPayload.processing,
//       ][index % 3], // Cycle through statuses
//     }));
//   }, [apiData]);

//   // Filter data based on status and search
//   const filteredData = useMemo(() => {
//     let filtered = transformedData;

//     // Filter by status (for future API integration)
//     if (filterStatus !== ListingStatus.All) {
//       const statusMap: Record<string, ListingStatusPayload> = {
//         [ListingStatus.Pending]: ListingStatusPayload.pending,
//         [ListingStatus.Approved]: ListingStatusPayload.approved,
//         [ListingStatus.Processing]: ListingStatusPayload.processing,
//       };
//       const statusValue = statusMap[filterStatus];
//       if (statusValue !== undefined) {
//         filtered = filtered.filter(
//           (bank: BankStats) => bank.status === statusValue
//         );
//       }
//     }

//     // Filter by search
//     if (searchParam) {
//       filtered = filtered.filter(
//         (bank: BankStats) =>
//           bank.bank_name.toLowerCase().includes(searchParam.toLowerCase()) ||
//           bank.id.toString().includes(searchParam) ||
//           bank.balance.toString().includes(searchParam)
//       );
//     }

//     return filtered;
//   }, [transformedData, filterStatus, searchParam]);
//   console.log('filtered data from bank-list :', filteredData);
//   console.log('data total : ', data?.total);

//   // Pagination logic
//   // const paginatedData = useMemo(() => {
//   //   const startIndex = currentPage * ITEMS_PER_PAGE;
//   //   const endIndex = startIndex + ITEMS_PER_PAGE;
//   //   return filteredData.slice(startIndex, endIndex);
//   // }, [filteredData, currentPage]);
//   const paginatedData = useMemo(() => {
//     const startIndex = currentPage * ITEMS_PER_PAGE;
//     const endIndex = startIndex + ITEMS_PER_PAGE;
//     return filteredData.slice(startIndex, endIndex);
//   }, [filteredData, currentPage]);

//   // const totalPages = Math.ceil(filteredData.length / ITEMS_PER_PAGE);
//   // const totalPages = Math.ceil((data?.total ?? 0) / ITEMS_PER_PAGE);
//   const totalPages = Math.ceil(
//     (data?.total ?? filteredData.length) / ITEMS_PER_PAGE
//   );

//   const handleSelectAll = useCallback(
//     (e: React.ChangeEvent<HTMLInputElement>) => {
//       if (e.target.checked) {
//         // const allIds = paginatedData.map((bank: BankStats) => bank.id);
//         const allIds = filteredData.map((bank: BankStats) => bank.id);
//         setSelectedIds(allIds);
//       } else {
//         setSelectedIds([]);
//       }
//     },
//     // [paginatedData]
//     [filteredData]
//   );

//   const handleCheckboxChange = useCallback((id: number) => {
//     setSelectedIds((prev) =>
//       prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
//     );
//   }, []);

//   const handleListAction = useCallback((action: string, id: number) => {
//     console.log(`Action: ${action}, Bank ID: ${id}`);
//     // Handle different actions here
//     switch (action) {
//       case ButtonActions.View:
//         console.log('View bank:', id);
//         break;
//       case ButtonActions.Edit:
//         console.log('Edit bank:', id);
//         break;
//       case ButtonActions.Delete:
//         console.log('Delete bank:', id);
//         break;
//       case ButtonActions.Export:
//         console.log('Export bank:', id);
//         break;
//       case ButtonActions.Download:
//         console.log('Download bank:', id);
//         break;
//       default:
//         console.log('Unknown action:', action);
//     }
//   }, []);

//   const handleHeaderActions = useCallback(
//     (actionType: string) => {
//       switch (actionType) {
//         case 'delete':
//           if (selectedIds.length > 0) {
//             console.log('Delete selected banks:', selectedIds);
//             // Handle bulk delete
//           }
//           break;
//         case 'download':
//           if (selectedIds.length > 0) {
//             console.log('Download selected banks:', selectedIds);
//             // Handle bulk download
//           }
//           break;
//         default:
//           console.log('Unknown header action:', actionType);
//       }
//     },
//     [selectedIds]
//   );

//   const handleSearch = useCallback(
//     (value: string) => {
//       const shouldShowClear = Boolean(value && value !== searchParam);
//       if (shouldShowClear) {
//         setSearchParam(value);
//         setShowClear(true);
//       } else {
//         setSearchParam('');
//         setSearchValue('');
//         setShowClear(false);
//       }
//     },
//     [searchParam]
//   );

//   const onSearchChange = useCallback(
//     (e: React.ChangeEvent<HTMLInputElement>) => {
//       const searchText = e.target.value;
//       setSearchValue(searchText);
//       setShowClear(false);
//       if (!searchText && searchParam) {
//         handleSearch(searchText);
//       }
//     },
//     [searchParam, handleSearch]
//   );

//   const onEnterPress = useCallback(
//     (e: React.KeyboardEvent<HTMLInputElement>) => {
//       if (e.key === KEY.ENTER) {
//         handleSearch(searchValue);
//       }
//     },
//     [handleSearch, searchValue]
//   );

//   const handlePageChange = useCallback((selectedItem: { selected: number }) => {
//     setCurrentPage(selectedItem.selected);
//     setSelectedIds([]); // Clear selection when page changes
//   }, []);

//   // const showingTheListItemCounter = useCallback(() => {
//   //   const startIndex = currentPage * ITEMS_PER_PAGE + 1;
//   //   const endIndex = Math.min(
//   //     (currentPage + 1) * ITEMS_PER_PAGE,
//   //     filteredData.length
//   //   );
//   //   return `${startIndex}-${endIndex} of ${filteredData.length}`;
//   // }, [currentPage, filteredData.length]);
//   const showingTheListItemCounter = useCallback(() => {
//     const total = data?.total ?? filteredData.length;
//     const startIndex = currentPage * ITEMS_PER_PAGE + 1;
//     const endIndex = Math.min((currentPage + 1) * ITEMS_PER_PAGE, total);
//     return `${startIndex}-${endIndex} of ${total}`;
//   }, [currentPage, data, filteredData.length]);

//   const getStatusText = useCallback((status: ListingStatusPayload): string => {
//     return BANK_STATUS_TEXT[status] || 'Unknown';
//   }, []);

//   const getStatusClass = useCallback((status: ListingStatusPayload): string => {
//     switch (status) {
//       case ListingStatusPayload.approved:
//         return 'status-badge status-approved';
//       case ListingStatusPayload.pending:
//         return 'status-badge status-pending';
//       case ListingStatusPayload.processing:
//         return 'status-badge status-processing';
//       case ListingStatusPayload.error:
//         return 'status-badge status-rejected';
//       case ListingStatusPayload.duplicate:
//         return 'status-badge status-rejected';
//       default:
//         return 'status-badge status-pending';
//     }
//   }, []);

//   const getFilterStatusClass = useCallback(
//     (currentStatus: string, targetStatus: string) => {
//       if (currentStatus === targetStatus) {
//         return `active ${currentStatus}`;
//       }
//       return '';
//     },
//     []
//   );

//   // Use action buttons from constants

//   const headerActionButtons = useMemo(
//     () => [
//       {
//         className: 'btn-primary deletebtntop',
//         icon: '/src/Assets/icons/delete-icon.svg',
//         alt: 'Delete',
//         label: 'Delete Selected',
//         disabled: selectedIds.length === 0,
//         actionType: 'delete',
//       },
//       {
//         className: 'btn-primary downloadjson',
//         icon: '/src/Assets/icons/download-icon.svg',
//         alt: 'Download',
//         label: 'Download Selected',
//         disabled: selectedIds.length === 0,
//         actionType: 'download',
//       },
//     ],
//     [selectedIds.length]
//   );

//   // const isAllSelected =
//   //   paginatedData.length > 0 && selectedIds.length === paginatedData.length;
//   const isAllSelected =
//     filteredData.length > 0 && selectedIds.length === filteredData.length;

//   const columns = useMemo(
//     () =>
//       getBankStatsTableColumns({
//         formatCurrency,
//         isAllSelected,
//         selectedIds,
//         handleSelectAll,
//         handleCheckboxChange,
//         handleListAction,
//         getStatusText,
//         getStatusClass,
//         actionButtons,
//       }),
//     [
//       isAllSelected,
//       selectedIds,
//       handleSelectAll,
//       handleCheckboxChange,
//       handleListAction,
//       getStatusText,
//       getStatusClass,
//     ]
//   );

//   return (
//     <div className="invoice-list">
//       <div className="invoice-list__header">
//         <h1 className="invoice-list__title">Bank Statistics</h1>

//         <div className="hdrright-actions">
//           <div className="search-bx">
//             <input
//               type="text"
//               alt="search"
//               placeholder="Search"
//               value={searchValue}
//               className="search-field"
//               onChange={onSearchChange}
//               onKeyDown={onEnterPress}
//             />
//             <button
//               className="saerch-btn"
//               onClick={() => handleSearch(searchValue)}
//             >
//               {showClear ? BUTTON_TEXT.CLEAR : BUTTON_TEXT.SEARCH}
//             </button>
//           </div>
//           <div className="invoice-list__filters">
//             {BANK_STATUS_LIST.map((status) => (
//               <button
//                 key={status}
//                 className={`filter-btn ${getFilterStatusClass(status, filterStatus)}`}
//                 onClick={() => setFilterStatus(status)}
//                 type="button"
//               >
//                 {status}
//               </button>
//             ))}
//           </div>

//           <div className="download-btns">
//             {headerActionButtons.map(
//               ({ className, icon, alt, label, disabled, actionType }) => (
//                 <button
//                   key={label}
//                   type="button"
//                   className={`${className}`}
//                   disabled={disabled}
//                   onClick={() => handleHeaderActions(actionType)}
//                 >
//                   <span className="btn-icon">
//                     <img src={icon} alt={alt} />
//                   </span>
//                   {label}
//                 </button>
//               )
//             )}
//           </div>
//         </div>
//       </div>

//       <CustomTable
//         columns={columns}
//         data={paginatedData}
//         // data={filteredData}
//         rowKey={(row: BankStats) => row.id}
//         handleSort={handleSort as any}
//         noDataText="No bank statistics found."
//       />

//       {totalPages > 1 && (
//         <div className="listing-pagination">
//           <div className="page-show">
//             <span>
//               Showing <strong>{showingTheListItemCounter()}</strong>
//             </span>
//           </div>
//           <ReactPaginate
//             previousLabel="Prev"
//             nextLabel="Next"
//             pageCount={totalPages}
//             onPageChange={handlePageChange}
//             containerClassName="pagination"
//             activeClassName="active"
//             pageRangeDisplayed={3}
//             marginPagesDisplayed={1}
//             forcePage={currentPage}
//           />
//         </div>
//       )}
//     </div>
//   );
// }

import React, { useMemo, useState, useCallback } from 'react';
import ReactPaginate from 'react-paginate';
import { useNavigate } from 'react-router-dom';
import { formatCurrency } from '../../../Shared/functions';
import { CustomTable } from '../CustomTable';
import { SortDirections } from '../CustomTable/helpers/interface';
import {
  BUTTON_TEXT,
  KEY,
  MODAL_MESSAGES,
  ROUTES,
} from '../../../Shared/Constants';
import {
  BankStats,
  BANK_STATUS_TEXT,
  BANK_STATUS_LIST,
  getBankStatsTableColumns,
  actionButtons,
  ButtonActions,
  ITEMS_PER_PAGE,
  ListingStatus,
  ListingStatusPayload,
  ConfirmationPopupDefaultValue,
} from './helpers';
import { useGetAllBankListQuery } from '../../../Services/Api/module/bankApi';
import CommonModal from '../CommonModal';
import { CommonErrorResponse } from '../../../Services/Api/Constants';
import { STATUS } from '../../../Shared/enum';
import useNotification from '../../../Hooks/useNotification';

interface PopupType {
  isOpen: boolean;
  title: string;
  type: ButtonActions | null;
  data: {
    bankId?: number;
    bankIds?: number[];
    companyName?: string | null;
  };
}

export default function BankStatsList() {
  const [sortKey, setSortKey] = useState<keyof BankStats | null>(null);
  const [sortDirection, setSortDirection] = useState<SortDirections | null>(
    SortDirections.ASC
  );
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [filterStatus, setFilterStatus] = useState<ListingStatus>(
    ListingStatus.All
  );
  const [searchValue, setSearchValue] = useState<string>('');
  const [searchParam, setSearchParam] = useState<string>('');
  const [showClear, setShowClear] = useState<boolean>(false);
  const [currentPage, setCurrentPage] = useState(0);
  const navigate = useNavigate();
  const notify = useNotification();
  const [confirmationModal, setConfirmationModal] = useState<PopupType>(
    ConfirmationPopupDefaultValue
  );
  // const [exportToTally, { isLoading: isLoadingExportToTally }] =
  //   useExportToTallyMutation();
  // const [exportToLocal, { isLoading: isLoadingExportToLocal }] =
  //   useExportToLocalMutation();

  const { data } = useGetAllBankListQuery(
    {
      page: currentPage + 1,
      limit: ITEMS_PER_PAGE,
      sortKey,
      sortDirection,
      search: String(searchParam),
    },
    { refetchOnMountOrArgChange: true }
  );
  // console.log('bank data from api', data);
  // console.log('current Page: ', currentPage);
  const handleSort = (
    sortingKey: keyof BankStats,
    sortingDirection: SortDirections
  ) => {
    console.log('sorting', sortingKey, sortingDirection);

    setSortKey(sortingKey);
    setSortDirection(sortingDirection);
  };

  // Get API data and transform with dummy values
  const apiData = data?.data || [];

  // Transform API data to include dummy balance and status
  const transformedData = useMemo(() => {
    return apiData.map((bank: any, index: number) => ({
      ...bank,
      balance: Math.floor(Math.random() * 10000000) + 100000, // Random balance between 100k and 10M
      currency: 'INR',
      status: [
        ListingStatusPayload.pending,
        ListingStatusPayload.approved,
        ListingStatusPayload.processing,
      ][index % 3], // Cycle through statuses
    }));
  }, [apiData]);

  // Filter data based on status and search
  const filteredData = useMemo(() => {
    let filtered = transformedData;

    // Filter by status (for future API integration)
    if (filterStatus !== ListingStatus.All) {
      const statusMap: Record<string, ListingStatusPayload> = {
        [ListingStatus.Pending]: ListingStatusPayload.pending,
        [ListingStatus.Approved]: ListingStatusPayload.approved,
        [ListingStatus.Processing]: ListingStatusPayload.processing,
      };
      const statusValue = statusMap[filterStatus];
      if (statusValue !== undefined) {
        filtered = filtered.filter(
          (bank: BankStats) => bank.status === statusValue
        );
      }
    }

    // Filter by search
    if (searchParam) {
      filtered = filtered.filter(
        (bank: BankStats) =>
          bank.bank_name.toLowerCase().includes(searchParam.toLowerCase()) ||
          bank.id.toString().includes(searchParam) ||
          bank.balance.toString().includes(searchParam)
      );
    }

    return filtered;
  }, [transformedData, filterStatus, searchParam]);
  console.log('filtered data from bank-list :', filteredData);
  console.log('data total : ', data?.total);

  // Pagination logic
  // const paginatedData = useMemo(() => {
  //   const startIndex = currentPage * ITEMS_PER_PAGE;
  //   const endIndex = startIndex + ITEMS_PER_PAGE;
  //   return filteredData.slice(startIndex, endIndex);
  // }, [filteredData, currentPage]);
  // const paginatedData = useMemo(() => {
  //   const startIndex = currentPage * ITEMS_PER_PAGE;
  //   const endIndex = startIndex + ITEMS_PER_PAGE;
  //   return filteredData.slice(startIndex, endIndex);
  // }, [filteredData, currentPage]);

  // const totalPages = Math.ceil(filteredData.length / ITEMS_PER_PAGE);
  // const totalPages = Math.ceil((data?.total ?? 0) / ITEMS_PER_PAGE);
  // const totalPages = Math.ceil(
  //   (data?.total ?? filteredData.length) / ITEMS_PER_PAGE
  // );
  const totalPages =
    filteredData.length === ITEMS_PER_PAGE ? currentPage + 2 : currentPage + 1;

  const handleSelectAll = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      if (e.target.checked) {
        // const allIds = paginatedData.map((bank: BankStats) => bank.id);
        const allIds = filteredData.map((bank: BankStats) => bank.id);
        setSelectedIds(allIds);
      } else {
        setSelectedIds([]);
      }
    },
    // [paginatedData]
    [filteredData]
  );

  const handleCheckboxChange = useCallback((id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
    );
  }, []);

  const handleEdit = useCallback(
    (bankId: number) => {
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
      const path = `${ROUTES.BANK_EDIT_PAGE}/${bankId}`;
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
        bankId: id,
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
          bankId: id,
          // companyName,
        },
      });
    },
    []
    // [companyName]
  );

  const handleDownload = useCallback((id: number, action: ButtonActions) => {
    setConfirmationModal({
      isOpen: true,
      title: MODAL_MESSAGES.DOWNLOAD_CONFIRMATION,
      type: action,
      data: {
        bankId: id,
      },
    });
  }, []);

  const handleListAction = useCallback(
    (action: ButtonActions, id: number) => {
      console.log(`Action: ${action}, Bank ID: ${id}`);
      // Handle different actions here
      switch (action) {
        case ButtonActions.Edit:
          return handleEdit(id);
        case ButtonActions.Delete:
          return handleDelete(id, action);
        case ButtonActions.ExportToTally:
          return handleExport(id, action);
        // return null;
        case ButtonActions.ExportToLocal:
          return handleDownload(id, action);
        // return null;
        default:
          return null;
      }
      // switch (action) {
      //   // case ButtonActions.View:
      //   //   console.log('View bank:', id);
      //   //   break;
      //   case ButtonActions.Edit:
      //     console.log('Edit bank:', id);
      //     break;
      //   case ButtonActions.Delete:
      //     console.log('Delete bank:', id);
      //     break;
      //   case ButtonActions.Export:
      //     console.log('Export bank:', id);
      //     break;
      //   case ButtonActions.Download:
      //     console.log('Download bank:', id);
      //     break;
      //   default:
      //     console.log('Unknown action:', action);
      // }
    },
    [handleDelete, handleDownload, handleEdit, handleExport]
  );

  const handleHeaderActions = useCallback(
    (actionType: ButtonActions) => {
      switch (actionType) {
        case ButtonActions.Delete:
          // if (selectedIds.length > 0) {
          //   console.log('Delete selected banks:', selectedIds);
          //   // Handle bulk delete
          // }
          // break;
          if (selectedIds.length > 0) {
            setConfirmationModal({
              isOpen: true,
              title: MODAL_MESSAGES.DELETE_ALL_CONFIRMATION,
              type: actionType,
              data: {
                bankIds: selectedIds,
              },
            });
          }
          break;
        case ButtonActions.ExportToLocal:
          // if (selectedIds.length > 0) {
          //   console.log('Download selected banks:', selectedIds);
          //   // Handle bulk download
          // }
          // break;
          setConfirmationModal({
            isOpen: true,
            title: selectedIds?.length
              ? MODAL_MESSAGES.EXPORT_SELECTED_APPROVED_TO_LOCAL_CONFIRMATION
              : MODAL_MESSAGES.EXPORT_ALL_APPROVED_TO_LOCAL_CONFIRMATION,
            type: actionType,
            data: {
              bankIds: selectedIds,
            },
          });
          break;
        default:
          // console.log('Unknown header action:', actionType);
          setConfirmationModal(ConfirmationPopupDefaultValue);
      }
    },
    [selectedIds]
  );

  const handleSearch = useCallback(
    (value: string) => {
      const shouldShowClear = Boolean(value && value !== searchParam);
      if (shouldShowClear) {
        setSearchParam(value);
        setShowClear(true);
      } else {
        setSearchParam('');
        setSearchValue('');
        setShowClear(false);
      }
    },
    [searchParam]
  );

  const onSearchChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const searchText = e.target.value;
      setSearchValue(searchText);
      setShowClear(false);
      if (!searchText && searchParam) {
        handleSearch(searchText);
      }
    },
    [searchParam, handleSearch]
  );

  const onEnterPress = useCallback(
    (e: React.KeyboardEvent<HTMLInputElement>) => {
      if (e.key === KEY.ENTER) {
        handleSearch(searchValue);
      }
    },
    [handleSearch, searchValue]
  );

  const handlePageChange = useCallback((selectedItem: { selected: number }) => {
    setCurrentPage(selectedItem.selected);
    setSelectedIds([]); // Clear selection when page changes
  }, []);

  // const showingTheListItemCounter = useCallback(() => {
  //   const startIndex = currentPage * ITEMS_PER_PAGE + 1;
  //   const endIndex = Math.min(
  //     (currentPage + 1) * ITEMS_PER_PAGE,
  //     filteredData.length
  //   );
  //   return `${startIndex}-${endIndex} of ${filteredData.length}`;
  // }, [currentPage, filteredData.length]);
  // const showingTheListItemCounter = useCallback(() => {
  //   const total = data?.total ?? filteredData.length;
  //   const startIndex = currentPage * ITEMS_PER_PAGE + 1;
  //   const endIndex = Math.min((currentPage + 1) * ITEMS_PER_PAGE, total);
  //   return `${startIndex}-${endIndex} of ${total}`;
  // }, [currentPage, data, filteredData.length]);
  const showingTheListItemCounter = useCallback(() => {
    const startIndex = currentPage * ITEMS_PER_PAGE + 1;
    const endIndex = startIndex + filteredData.length - 1;

    return `${startIndex}-${endIndex}`;
  }, [currentPage, filteredData.length]);

  const getStatusText = useCallback((status: ListingStatusPayload): string => {
    return BANK_STATUS_TEXT[status] || 'Unknown';
  }, []);

  const getStatusClass = useCallback((status: ListingStatusPayload): string => {
    switch (status) {
      case ListingStatusPayload.approved:
        return 'status-badge status-approved';
      case ListingStatusPayload.pending:
        return 'status-badge status-pending';
      case ListingStatusPayload.processing:
        return 'status-badge status-processing';
      case ListingStatusPayload.error:
        return 'status-badge status-rejected';
      case ListingStatusPayload.duplicate:
        return 'status-badge status-rejected';
      default:
        return 'status-badge status-pending';
    }
  }, []);

  const getFilterStatusClass = useCallback(
    (currentStatus: string, targetStatus: string) => {
      if (currentStatus === targetStatus) {
        return `active ${currentStatus}`;
      }
      return '';
    },
    []
  );

  // Use action buttons from constants

  const headerActionButtons = useMemo(
    () => [
      {
        className: 'btn-primary downloadjson',
        icon: '/src/Assets/icons/download-icon.svg',
        alt: 'Download',
        label: 'Download Selected',
        disabled: selectedIds.length === 0,
        actionType: ButtonActions.ExportToLocal,
      },
      {
        className: 'btn-primary deletebtntop',
        icon: '/src/Assets/icons/delete-icon.svg',
        alt: 'Delete',
        label: 'Delete Selected',
        disabled: selectedIds.length === 0,
        actionType: ButtonActions.Delete,
      },
    ],
    [selectedIds.length]
  );

  const handleDeleteStatements = async (
    bankId?: number,
    bankIds?: number[]
  ) => {
    // await deleteStatements({ bankId, bankIds }).unwrap();
    if (bankId) {
      alert(`Statment Deleted ${bankId}`);
    } else {
      alert('Multiple Statements Deleted');
    }
    console.log('bankIds: ', bankIds);
    // const updatedSocketFiles = uploadedListItems
    //   .map((fileArray) => {
    //     if (Array.isArray(fileArray)) {
    //       if (bankId) {
    //         return fileArray.filter((file) => file.id !== bankId);
    //       }
    //       if (bankIds && bankIds.length > 0) {
    //         return fileArray.filter((file) => !bankIds.includes(file.id));
    //       }
    //       return fileArray;
    //     }
    //     return fileArray;
    //   })
    //   .filter((fileArray) => Array.isArray(fileArray) && fileArray.length > 0);
    // setUploadedListItems(updatedSocketFiles as SocketFile[]);
    // setSelectedIds([]);
    // notify(MESSAGES.NOTIFICATION.INVOICE_DELETED_SUCCESSFULLY);
    // refetch();
  };

  const handleExportStatToTally = async (
    bankId?: number,
    bankIds?: number[],
    companyNameParam?: string | null
  ) => {
    if (bankId) {
      alert(`Exported to tally ${bankId}`);
    } else {
      alert('Multiple Statements Exported To Tally');
    }
    console.log('bankIds & companyNameParam : ', bankIds, companyNameParam);
  };

  const handleExportStatToLocal = async (
    bankId?: number,
    bankIds?: number[]
  ) => {
    if (bankId) {
      alert(`Exported to Local ${bankId}`);
    } else {
      alert('Multiple Statements Exported To Local');
    }
    console.log('bankIds : ', bankIds);
  };

  const resetStateAfterSuccess = () => {
    setSelectedIds([]);
    // setSelectedApprovedIds([]);
    setCurrentPage(0);
    setConfirmationModal(ConfirmationPopupDefaultValue);
  };

  const onModalOk = async () => {
    try {
      const { type, data: modalData } = confirmationModal;

      if (!modalData?.bankId && !modalData?.bankIds?.length) return;

      switch (type) {
        case ButtonActions.Delete:
          await handleDeleteStatements(modalData.bankId, modalData.bankIds);
          break;

        case ButtonActions.ExportToTally:
          await handleExportStatToTally(
            modalData.bankId,
            modalData.bankIds
            // companyName
          );
          break;

        case ButtonActions.ExportToLocal:
          await handleExportStatToLocal(modalData.bankId, modalData.bankIds);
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

  // const isAllSelected =
  //   paginatedData.length > 0 && selectedIds.length === paginatedData.length;
  const isAllSelected =
    filteredData.length > 0 && selectedIds.length === filteredData.length;

  const columns = useMemo(
    () =>
      getBankStatsTableColumns({
        formatCurrency,
        isAllSelected,
        selectedIds,
        handleSelectAll,
        handleCheckboxChange,
        handleListAction,
        getStatusText,
        getStatusClass,
        actionButtons,
      }),
    [
      isAllSelected,
      selectedIds,
      handleSelectAll,
      handleCheckboxChange,
      handleListAction,
      getStatusText,
      getStatusClass,
    ]
  );

  return (
    <div className="invoice-list">
      <div className="invoice-list__header">
        <h1 className="invoice-list__title">Bank Statistics</h1>

        <div className="hdrright-actions">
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
            {BANK_STATUS_LIST.map((status) => (
              <button
                key={status}
                className={`filter-btn ${getFilterStatusClass(status, filterStatus)}`}
                onClick={() => setFilterStatus(status)}
                type="button"
              >
                {status}
              </button>
            ))}
          </div>

          <div className="download-btns">
            {headerActionButtons.map(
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
      {/* {`${console.log('filtered_data at last : ', filteredData)}`} */}
      <CustomTable
        columns={columns}
        // data={paginatedData}
        data={filteredData}
        rowKey={(row: BankStats) => row.id}
        handleSort={handleSort as any}
        noDataText="No bank statistics found."
      />

      {/* {totalPages > 1 && ( */}
      {filteredData.length > 0 && (
        <div className="listing-pagination">
          <div className="page-show">
            <span>
              Showing <strong>{showingTheListItemCounter()}</strong>
            </span>
          </div>
          <ReactPaginate
            previousLabel="Prev"
            nextLabel="Next"
            pageCount={totalPages}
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
        disbableOk={false}
        // disbableOk={isLoadingExportToTally || isLoadingExportToLocal}
        message={confirmationModal.title}
      />
    </div>
  );
}
