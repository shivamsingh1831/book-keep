// Libraries
import { useEffect, useMemo, useRef, useState } from 'react';
import { useSelector } from 'react-redux';
import {
  useLocation,
  useNavigate,
  useParams,
  useSearchParams,
} from 'react-router-dom';
// Constants
import {
  API_BASE_URL,
  CommonErrorResponse,
  ExtractedData,
} from '../../Services/Api/Constants';
import {
  FILE_TYPES,
  MESSAGES,
  MODAL_MESSAGES,
  ROUTES,
} from '../../Shared/Constants';
import { ListingStatus } from '../../Components/Molecules/InvoiceList/helpers/enum';
// Hooks
import useNotification from '../../Hooks/useNotification';
import { RootState } from '../../Store';
// Utils
import {
  useEditDataQuery,
  useOnSubmitMutation,
} from '../../Services/Api/module/fileApi';
import { generateStatusPayload } from '../../Components/Molecules/InvoiceList/helpers/utils';
import { STATUS } from '../../Shared/enum';
import PreviewPageTemplate from '../../Components/Template/PreviewPageTemplate';
import { reorderExtractedData } from './helpers/utils';
import {
  getUpdatedItemField,
  getUpdatedTaxFields,
} from '../../Components/Molecules/SpreadSheet/helper/utils';

const EditPage = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const notify = useNotification();
  const { invoiceId } = useParams();

  const companyName = useSelector(
    (state: RootState) => state.common.companyName
  );

  const [prevInvoiceId, setPrevInvoiceId] = useState<number | null>(null);
  const [nextInvoiceId, setNextInvoiceId] = useState<number | null>(null);
  const [extractedData, setExtractedData] = useState<ExtractedData | null>(
    null
  );
  const [params] = useSearchParams();
  const [isApproved, setIsApproved] = useState(false);
  const [isSubmitDisable, setIsSubmitDisable] = useState(false);
  const [confirmationModal, setConfirmationModal] = useState(false);

  const oldStateRef = useRef<ExtractedData | null>(null);
  const [onSubmit] = useOnSubmitMutation();

  const statusParam = params.get('status') as ListingStatus;
  const validStatus = Object.values(ListingStatus).includes(statusParam)
    ? statusParam
    : ListingStatus.All;

  useEffect(() => {
    if (!invoiceId) navigate(ROUTES.LISTING);
  }, [invoiceId, navigate]);

  const {
    data,
    error,
    isFetching: loading,
  } = useEditDataQuery(
    {
      invoiceId: Number(invoiceId),
      sortKey: params.get('sortKey'),
      sortDirection: Number(params.get('sortDirection') ?? -1),
      search: params.get('search') ?? '',
      status: generateStatusPayload(validStatus),
      company: companyName,
    },
    {
      skip: !invoiceId,
      refetchOnMountOrArgChange: true,
    }
  );

  const extractedEditData = useMemo(() => {
    if (data) {
      return data.data;
    }
    return null;
  }, [data]);

  console.log('data from edit page: ', data);
  useEffect(() => {
    if (data) {
      const rawData = data.data?.data;
      setIsSubmitDisable(data.data?.approved);

      const orderedData = reorderExtractedData(rawData);
      if (orderedData) {
        setExtractedData(() => {
          const updatedData = { ...orderedData };
          const { updatedFields, totalTax } = getUpdatedItemField(
            orderedData?.items
          );
          Object.keys(orderedData).forEach((key) => {
            if (key === 'items') {
              updatedData[key] = updatedFields ?? [];
            } else if (key === 'taxDetails') {
              updatedData[key] = getUpdatedTaxFields(
                orderedData[key],
                totalTax ?? {
                  cgstAmount: 0,
                  sgstAmount: 0,
                  igstAmount: 0,
                  vatAmount: 0,
                  totalAmount: 0,
                }
              );
            }
          });
          return updatedData;
        });
        oldStateRef.current = JSON.parse(JSON.stringify(orderedData));
      }

      setPrevInvoiceId(data.prevId);
      setNextInvoiceId(data.nextId);
    }
  }, [data]);

  const handleSave = async () => {
    if (extractedEditData && extractedEditData.id === undefined) {
      notify(MESSAGES.NOTIFICATION.INVOICE_ID_NOT_FOUND);
      return;
    }
    console.log('final submit data extracted : ', extractedData);
    try {
      await onSubmit({
        invoiceId: extractedEditData.id,
        isApproved,
        data: extractedData!,
      });
      console.log('final submit data extractedEdit: ', extractedEditData);
      oldStateRef.current = JSON.parse(JSON.stringify(extractedData));
      notify(MESSAGES.NOTIFICATION.SAVED);
      navigate(`${ROUTES.LISTING}${location.search}`);
    } catch (errorCatch) {
      const errorObj = errorCatch as CommonErrorResponse;
      notify(
        errorObj.data.message || MESSAGES.NOTIFICATION.SOMETHING_WENT_WRONG,
        {
          type: STATUS.error,
        }
      );
    }
  };

  const handleDiscard = () => {
    navigate(`${ROUTES.LISTING}${location.search}`);
  };
  const onCloseModal = () => setConfirmationModal(false);
  const onConfirmModal = () => handleDiscard();
  const handleBack = () => handleDiscard();

  return (
    <PreviewPageTemplate
      isImage={extractedEditData && extractedEditData.type === FILE_TYPES.IMAGE}
      fileUrl={
        extractedEditData && `${API_BASE_URL}/${extractedEditData.mediaUrl}`
      }
      extractedData={extractedData}
      setExtractedData={setExtractedData}
      oldStateRef={oldStateRef}
      loading={loading}
      error={!!error}
      wholeExtractedData={extractedEditData}
      handleSave={handleSave}
      confirmationModalMsg={MODAL_MESSAGES.EDIT_INVOICE_CONFIRMATION}
      onCloseModal={onCloseModal}
      onConfirmModal={onConfirmModal}
      confirmModal={confirmationModal}
      handleBack={handleBack}
      isSubmitDisable={isSubmitDisable}
      setIsSubmitDisable={setIsSubmitDisable}
      setIsApproved={setIsApproved}
      prevInvoiceId={prevInvoiceId}
      nextInvoiceId={nextInvoiceId}
    />
    // <div className="invoice_preview">
    //   <PreviewWrapper
    //     left={
    //       <div className="file-previewbx">
    //         <FilePreviewer
    //           isImage={extractedEditData && extractedEditData.type}
    //           fileUrl={
    //             extractedEditData &&
    //             `${API_BASE_URL}/${extractedEditData.mediaUrl}`
    //           }
    //         />
    //       </div>
    //     }
    //     right={
    //       <div className="extracted-filedsbx">
    //         <div className="fields-top-section">
    //           <h2>File Fields</h2>
    //           <div className="top-actions">
    //             {extractedData &&
    //               statusText.status !== INVOICE_STATUS.APPROVED && (
    //                 <button
    //                   onClick={onApproveAllFields}
    //                   className="approve-btn"
    //                   type="button"
    //                 >
    //                   <span>
    //                     <img src={IMAGES.tickIcon} alt="save-icon" />
    //                   </span>
    //                   Approve All
    //                 </button>
    //               )}
    //           </div>
    //         </div>
    //         <div className="fields-data">
    //           <div className="fields">
    //             <ExtractedFields
    //               data={extractedData}
    //               setData={setExtractedData}
    //               oldStateRef={oldStateRef}
    //               loading={loading}
    //               error={!!error}
    //               invoiceId={extractedEditData && extractedEditData.id}
    //               setIsSubmitDisable={setIsSubmitDisable}
    //             />
    //           </div>
    //         </div>
    //         <div className="fields-bottom-section">
    //           <h3>
    //             Status:{' '}
    //             <span className={`${statusText.status}`}>
    //               {statusText.status}
    //             </span>
    //           </h3>
    //           <div className="bottom-actions">
    //             <button type="button" className="back-btn" onClick={handleBack}>
    //               <span>
    //                 {' '}
    //                 <img src={IMAGES.backIcon} alt="back-icon" />
    //               </span>{' '}
    //               Back
    //             </button>

    //             <button
    //               onClick={handleSave}
    //               className="draft-save-btn ms-auto"
    //               type="button"
    //               disabled={isSubmitDisable}
    //             >
    //               <span>
    //                 <img src={IMAGES.saveIcon} alt="save-icon" />
    //               </span>
    //               {statusText.buttonText}
    //             </button>
    //           </div>
    //         </div>
    //       </div>
    //     }
    //   />
    //   <CommonModal
    //     isOpen={confirmationModal}
    //     onRequestClose={() => setConfirmationModal(false)}
    //     onOk={() => {
    //       handleDiscard();
    //     }}
    //     message={MODAL_MESSAGES.EDIT_INVOICE_CONFIRMATION}
    //   />
    // </div>
  );
};

export default EditPage;
