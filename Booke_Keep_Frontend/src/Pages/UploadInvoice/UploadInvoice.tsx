// Components
import { useLocation } from 'react-router-dom';
// components
import FileUploader from '../../Components/Cells/FileUploader';

// constants
import { STRINGS } from '../../Shared/Constants';

// styles
import './UploadInvoice.scss';

function UploadInvoice() {
  const location = useLocation();
  const { data, bankName = '' } = location.state;

  return (
    <div className="file-uploadbx">
      <div className="fileupload-main">
        <div className="fileupload-page">
          <div className="page-title">
            <h1>{STRINGS.UPLOAD_FILE}</h1>
          </div>
          <FileUploader uploadData={data} bankName={bankName} />
        </div>
      </div>

      {/* {invoices.length > 0 && uploadPopup && (
        <UploadedFiles setUploadPopup={setUploadPopup} />
      )} */}
    </div>
  );
}

export default UploadInvoice;
