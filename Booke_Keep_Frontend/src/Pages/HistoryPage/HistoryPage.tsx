import React from 'react';
import './HistoryPage.scss';

import { useSelector } from 'react-redux';
import moment from 'moment';
import { useGetHistoryQuery } from '../../Services/Api/module/historyApi';
import IMAGES from '../../Shared/Images';
import { RootState } from '../../Store';
import { DATE_FORMATS, STRINGS } from '../../Shared/Constants';

interface HistoryPageProps {
  onClose: () => void;
}
type FileError = {
  name: string;
  message: string; // e.g., "Error While Processing"
  createdAt: string; // e.g., "2025-06-11 12:30:00"
};

type ErrorLogEntry = {
  date: string; // e.g., "2025-06-11"
  files: FileError[];
};

const HistoryPage: React.FC<HistoryPageProps> = ({ onClose }) => {
  const { companyName } = useSelector((state: RootState) => state.common);

  const { data } = useGetHistoryQuery({ companyName });
  // change by ss
  console.log('data from view logs: ', data);

  return (
    <div className="history-modal-overlay">
      <div className="history-modal-content">
        <div className="popup-header">
          <h3>File Processing Logs</h3>
          <button onClick={onClose} className="close-btn">
            <img src={IMAGES.closeIcon} alt="close" />
          </button>
        </div>

        {/* change by ss */}
        {/* <div className="history-content">
          <div className='nodata'>
            <p>No Error Logs Found</p>
          </div> */}
        <div className="history-content">
          {!data || data.length === 0 ? (
            // <div className="nodata">
            //   <p>No logs to show</p>
            // </div>
            <div className="nodata">
              <div className="nodata-box">
                <img src={IMAGES.FileIcon2} alt="no logs" />
                <h4>No logs to show</h4>
                <p>No file processing errors were found.</p>
              </div>
            </div>
          ) : (
            <div className="history-logouter">
              {data?.map((logs: ErrorLogEntry) => (
                <div key={logs?.date} className="history-log">
                  <h4>{logs?.date}</h4>
                  <div className="log-data">
                    <table className="table-responsive">
                      <thead>
                        <tr>
                          <th>File Name</th>
                          <th>Status</th>
                          <th>Error Message</th>
                          <th>Time</th>
                        </tr>
                      </thead>
                      <tbody>
                        {logs?.files?.map((fileData) => (
                          <tr key={`${fileData?.name}-${fileData?.createdAt}`}>
                            <td>{fileData?.name}</td>
                            <td className="failed">Failed</td>
                            <td>{fileData?.message}</td>
                            <td>
                              {fileData?.createdAt
                                ? moment(fileData?.createdAt).format(
                                    DATE_FORMATS.TIME
                                  )
                                : STRINGS.HYPHEN}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default HistoryPage;
