// Libs
import { useEffect, useMemo, useState, useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';

// components
import { Maximize2 } from 'lucide-react';
import FilePreviewer from '../../Atoms/FilePreviewer';
import PreviewWrapper from '../../Cells/PreviewWrapper';
import CommonModal from '../../Molecules/CommonModal';
import ExtractedFields from '../../Molecules/ExtractedFields';
import FilterMenu from '../../Molecules/FilterMenu';

// constants and utils
import { ListingStatus } from '../../Molecules/InvoiceList/helpers/enum';
import IMAGES from '../../../Shared/Images';
import {
  approveAllFields,
  areAllFieldsApproved,
  checkAllFieldsValid,
} from '../../../Shared/functions';

import {
  ExtractedData,
  ExtractedDataResponse,
} from '../../../Services/Api/Constants';
import {
  BUTTON_TEXT,
  INVOICE_STATUS,
  LABELS,
  ValidFieldFlags,
  MESSAGES,
  ROUTES,
} from '../../../Shared/Constants';
import PreviewModal from '../../Molecules/PreviewModal/PreviewModal';

type PreviewPageTemplateProps = {
  prevInvoiceId: number | null;
  nextInvoiceId: number | null;
  isImage: boolean;
  fileUrl: string;
  extractedData: ExtractedData | null;
  setExtractedData: React.Dispatch<React.SetStateAction<ExtractedData | null>>;
  oldStateRef: React.MutableRefObject<ExtractedData | null>;
  loading: boolean;
  error: boolean;
  wholeExtractedData: ExtractedDataResponse;
  handleSave: () => void;
  confirmationModalMsg: string;
  onCloseModal: () => void;
  onConfirmModal: () => void;
  confirmModal: boolean;
  handleBack: () => void;
  isSubmitDisable: boolean;
  setIsSubmitDisable: React.Dispatch<React.SetStateAction<boolean>>;
  setIsApproved: React.Dispatch<React.SetStateAction<boolean>>;
  onRetry?: () => void;
  onApproveAllWithAPI?: (approveForAll: boolean) => Promise<void>;
};

const PreviewPageTemplate: React.FC<PreviewPageTemplateProps> = ({
  prevInvoiceId,
  nextInvoiceId,
  isImage,
  fileUrl,
  extractedData,
  setExtractedData,
  oldStateRef,
  loading,
  error,
  wholeExtractedData,
  handleSave,
  confirmModal,
  handleBack,
  onCloseModal,
  onConfirmModal,
  confirmationModalMsg,
  isSubmitDisable,
  setIsSubmitDisable,
  setIsApproved,
  onRetry = () => {},
}) => {
  const navigate = useNavigate();
  const { search } = useLocation();
  const [isFullscreen, setIsFullscreen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const [isPreviewOpen, setPreviewOpen] = useState(false);
  const [statusText, setStatusText] = useState({
    buttonText: BUTTON_TEXT.PENDING,
    status: INVOICE_STATUS.PENDING,
  });

  const [showEmailModal, setShowEmailModal] = useState(false);
  const [isValidFieldsFlag, setIsValidFieldsFlag] = useState<ValidFieldFlags>(
    {}
  );

  const [numPages, setNumPages] = useState<number>(0);
  const [pageNumber, setPageNumber] = useState<number>(1);

  const isValid = useMemo(() => {
    return checkAllFieldsValid(isValidFieldsFlag);
  }, [isValidFieldsFlag]);

  const onApproveAllFields = () => {
    if (extractedData) {
      const updatedState = approveAllFields(extractedData);
      setExtractedData(updatedState);
      setShowEmailModal(true);
    }
  };

  const handleEmailModalOk = async () => {
    // incase when user clicks on yes
  };

  const handleEmailModalClose = async () => {
    setShowEmailModal(false);
  };

  useEffect(() => {
    if (extractedData && areAllFieldsApproved(extractedData)) {
      setStatusText({
        buttonText: BUTTON_TEXT.SAVE,
        status: INVOICE_STATUS.APPROVED,
      });
      setIsApproved(true);
    } else {
      setIsApproved(false);
      setStatusText({
        buttonText: BUTTON_TEXT.PENDING,
        status: INVOICE_STATUS.PENDING,
      });
    }
  }, [extractedData, setIsApproved]);

  const handleNavigate = (invoiceId: number) => {
    const query = search ?? '';
    navigate(`${ROUTES.EDIT}/${invoiceId}${query}`);
  };

  const handleApplyFilters = (filters: {
    search: string;
    status: ListingStatus;
  }) => {
    const params = new URLSearchParams();
    if (filters.status && filters.status !== ListingStatus.All) {
      params.set('status', filters.status);
    }
    if (filters.search) {
      params.set('search', filters.search);
    }
    // navigate(`${ROUTES.LISTING}?${params.toString()}`);
  };
  return (
    <div
      ref={containerRef}
      className={`invoice-preview ${isFullscreen ? 'fullscreen' : ''}`}
    >
      <div className="top_bar d-flex justify-content-between align-items-center px-3 py-3 border-bottom border-top">
        <div className="invoice_info d-flex gap-3 align-items-center">
          <button
            type="button"
            className="back-btn d-flex text-white gap-2"
            onClick={handleBack}
          >
            <span className="lh-22">
              <img src={IMAGES.backIcon} alt="back-icon" />
            </span>
            {/* {BUTTON_TEXT.BACK} */}
          </button>
          <h4 className="d-flex mb-0">
            {LABELS.INVOICE} <span>#{wholeExtractedData?.id}</span>
          </h4>
        </div>
        <div className="filter-menu">
          <FilterMenu onApply={handleApplyFilters} />
        </div>
      </div>
      <PreviewWrapper
        left={
          <>
            <button
              onClick={() => {
                setPreviewOpen(true);
              }}
              className="button-fullscreen"
              type="button"
            >
              <Maximize2 size={20} />
            </button>
            <div className="file-previewbx">
              <FilePreviewer
                containerRef={containerRef}
                isFullscreen={isFullscreen}
                setIsFullscreen={setIsFullscreen}
                isImage={isImage}
                fileUrl={fileUrl}
                pageNumber={pageNumber}
                setPageNumber={setPageNumber}
                numPages={numPages}
                setNumPages={setNumPages}
              />
            </div>

            <div className="fields-bottom-section p-3 d-flex justify-content-between align-items-center w-100">
              <button
                onClick={() => handleNavigate(prevInvoiceId ?? -1)}
                className={`draft-save-btn text-white align-self-center gap-2 d-flex ${!prevInvoiceId ? 'disabled' : ''}`}
                type="button"
                disabled={loading || !prevInvoiceId}
              >
                <img src={IMAGES.backIcon} alt="save-icon" />
                {BUTTON_TEXT.PREV}
              </button>

              {/* <h3 className="invoice-title">
                {LABELS.INVOICE} <span>#{wholeExtractedData?.id}</span>
              </h3> */}

              <button
                onClick={() => handleNavigate(nextInvoiceId ?? -1)}
                className={`draft-save-btn text-white align-self-center d-flex gap-2 ${!nextInvoiceId ? 'disabled' : ''}`}
                type="button"
                disabled={loading || !nextInvoiceId}
              >
                {BUTTON_TEXT.NEXT}
                <img src={IMAGES.forwardIcon} alt="save-icon" />
              </button>
            </div>
          </>
        }
        right={
          <div className="extracted-filedsbx">
            {/* <div className="fields-top-section">
              <div className="d-flex gap-2">
                {!isImage && numPages > 0 && (
                  <div className="pdf-pages d-flex align-items-center">
                    <span className="page-info">
                      <strong>
                        {pageNumber} of {numPages}
                      </strong>
                    </span>
                  </div>
                )}
                <div className="top-actions">
                  {extractedData &&
                    statusText.status !== INVOICE_STATUS.APPROVED &&
                    isValid && (
                      <button
                        onClick={onApproveAllFields}
                        className="approve-btn"
                        type="button"
                      >
                        <span>
                          <img src={IMAGES.tickIcon} alt="save-icon" />
                        </span>
                        {BUTTON_TEXT.APPROVE_ALL}
                      </button>
                    )}
                </div>
              </div>
            </div> */}
            <div className="top-status d-flex justify-content-between align-items-center">
              <div className="heading2">
                <h4 className="mb-0">Invoice Details</h4>
              </div>
              <div className="status-text status-bg">
                <span className={`${statusText.status}`}>
                  {statusText.status}
                </span>
              </div>
            </div>
            <div className="fields-data p-3">
              <div className="fields">
                <ExtractedFields
                  data={extractedData}
                  setData={setExtractedData}
                  oldStateRef={oldStateRef}
                  loading={loading}
                  error={error}
                  invoiceId={wholeExtractedData?.id?.toString()}
                  setIsSubmitDisable={setIsSubmitDisable}
                  onRetry={onRetry}
                  setIsValidFieldsFlag={setIsValidFieldsFlag}
                />
              </div>
            </div>
            <div className="fields-bottom-section border-top">
              <div className="bottom-actions">
                <>
                  {extractedData &&
                    statusText.status !== INVOICE_STATUS.APPROVED &&
                    isValid && (
                      <button
                        onClick={onApproveAllFields}
                        className="approve-btn"
                        type="button"
                      >
                        <span>
                          <img src={IMAGES.tickIcon} alt="save-icon" />
                        </span>
                        {BUTTON_TEXT.APPROVE_ALL}
                      </button>
                    )}
                </>
                <button
                  onClick={handleSave}
                  className="draft-save-btn ms-auto"
                  type="button"
                  disabled={isSubmitDisable || !isValid || loading}
                >
                  <span>
                    <img src={IMAGES.saveIcon} alt="save-icon" />
                  </span>
                  {statusText.buttonText}
                </button>
              </div>
            </div>
          </div>
        }
      />
      <PreviewModal
        isOpen={isPreviewOpen}
        onRequestClose={() => setPreviewOpen(false)}
        showFooter={false}
        onOk={() => console.log('Confirmed')}
      >
        <FilePreviewer
          containerRef={containerRef}
          isFullscreen={isFullscreen}
          setIsFullscreen={setIsFullscreen}
          isImage={isImage}
          fileUrl={fileUrl}
          pageNumber={pageNumber}
          setPageNumber={setPageNumber}
          numPages={numPages}
          setNumPages={setNumPages}
        />
      </PreviewModal>
      <CommonModal
        isOpen={confirmModal}
        onRequestClose={onCloseModal}
        onOk={onConfirmModal}
        message={confirmationModalMsg}
      />

      <CommonModal
        isOpen={showEmailModal}
        onRequestClose={handleEmailModalClose}
        onOk={handleEmailModalOk}
        message={MESSAGES.NOTIFICATION.SAVE_EMAIL}
        okText={MESSAGES.NOTIFICATION.YES}
        closeText={MESSAGES.NOTIFICATION.NO}
      />
    </div>
  );
};

export default PreviewPageTemplate;
