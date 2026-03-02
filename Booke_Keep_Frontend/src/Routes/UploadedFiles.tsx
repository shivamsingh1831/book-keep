import { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { RootState } from '../Store';
import { setUploadedFiles } from '../Store/Loader';
import FilePreviewer from '../Components/Atoms/FilePreviewer';
import IMAGES from '../Shared/Images';
import { INVOICE } from '../Shared/Constants';

interface UploadedFilesProps {
  setUploadPopup: (val: boolean) => void;
}
interface Invoice {
  name: string;
  fileUrl: string;
  type: string;
}
const UploadedFiles = ({ setUploadPopup }: UploadedFilesProps) => {
  const invoices: Invoice[] = useSelector(
    (state: RootState) => state.loader.uploadedFiles
  );

  const [selectedInvoice, setSelectedInvoice] = useState(
    invoices[0]?.name.split('.')[0]
  );
  const [choosenFile, setChoosenFile] = useState(false);
  const dispatch = useDispatch();
  const [fileUrl, setFileUrl] = useState(invoices[0]?.name);
  const [numPages, setNumPages] = useState<number>(0);
  const [pageNumber, setPageNumber] = useState<number>(1);

  const handleDelete = (e: React.MouseEvent, indexToDelete: number) => {
    e.stopPropagation();
    const updated = invoices.filter((_, index) => index !== indexToDelete);
    dispatch(setUploadedFiles(updated));
  };

  const clickedInvoice = (item: Invoice) => {
    setSelectedInvoice(item?.name.split('.')[0]);
    setFileUrl(item?.name);
  };

  const closePopup = () => {
    setUploadPopup(false);
  };

  return (
    <div className="ReactModalPortal">
      <div className="ReactModal__Overlay ReactModal__Overlay--after-open common-modal__overlay">
        <div className="panes">
          <div className="left-pane">
            <div className="selected-invoice">
              <h4>{selectedInvoice}</h4>
            </div>
            <div className="file-previewbx">
              <FilePreviewer
                isImage={/\.(jpg|jpeg|png|gif|bmp|webp)$/i.test(fileUrl)}
                fileUrl={fileUrl}
                numPages={numPages}
                pageNumber={pageNumber}
                setNumPages={setNumPages}
                setPageNumber={setPageNumber}
              />
            </div>
          </div>
          <div className="right-pane">
            <div className="right-pane-voices">
              <span>{INVOICE.SELECT}</span>
              <button onClick={closePopup} className="closebtn">
                <img src={IMAGES.closeIcon} alt="Close" width={20} />
              </button>
            </div>
            <div className="list-invoices">
              <div className="invoices-wrapper">
                {invoices?.map((item: Invoice, index: number) => (
                  <div
                    className={`invoices-item ${choosenFile ? '' : 'sd'}`}
                    key={item?.type}
                    onClick={() => {
                      clickedInvoice(item);
                      setChoosenFile(true);
                    }}
                  >
                    <div className="invoices">
                      <div className="item-icon">
                        <img src={IMAGES.fileIcon} alt="Delete" width={18} />
                      </div>
                      <div>
                        <p>{item?.name.split('.')[0]}</p>
                        <span className="file-type">{item?.type}</span>
                      </div>
                    </div>
                    <div className="delete-invoice">
                      <button
                        onClick={(e) => {
                          handleDelete(e, index);
                        }}
                        className="delete-button"
                      >
                        <img
                          src={IMAGES.DeleteredIcon}
                          alt="Delete"
                          width={18}
                        />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="upload-invoice">
              <button className="upload-button">
                <img src={IMAGES.uploadIcon} width={18} alt="Upload" />
                {INVOICE.UPLOAD}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
export default UploadedFiles;
