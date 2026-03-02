// libs
import React from 'react';
import { useNavigate } from 'react-router-dom';

// constants
import { ROUTES, UPLOAD_CONFIG } from '../../Shared/Constants';
import { BANK_NAMES } from './helper/constant';

const BankNameListing: React.FC = () => {
  const navigate = useNavigate();

  const handleBankClick = (bankName: string) => {
    navigate(ROUTES.UPLOAD_INVOICE, {
      state: { data: UPLOAD_CONFIG.BANK_STATEMENT, bankName },
    });
  };

  return (
    <div className="max-w-6xl mx-auto p-6 bg-white rounded-xl shadow-lg ring-1 ring-gray-100 mt-12">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">
          Choose Your Bank
        </h2>
        <p className="text-gray-500">
          Select your bank to proceed with bank statement upload.
        </p>
      </div>

      <div className="flex overflow-x-auto pb-4 -mx-2 scrollbar-hide">
        <div className="flex space-x-4 px-2">
          {BANK_NAMES.map((bank) => (
            <button
              key={bank}
              onClick={() => handleBankClick(bank)}
              className="flex-shrink-0 w-48 p-4 bg-white hover:bg-gray-50 rounded-lg border border-gray-200 shadow-xs hover:shadow-sm transition-all duration-200 ease-in-out transform hover:-translate-y-0.5 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50 active:bg-blue-50 active:border-blue-200"
            >
              <div className="flex items-center space-x-3">
                <div className="w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-600">
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className="h-5 w-5"
                    viewBox="0 0 20 20"
                    fill="currentColor"
                  >
                    <path
                      fillRule="evenodd"
                      d="M4 4a2 2 0 00-2 2v4a2 2 0 002 2V6h10a2 2 0 00-2-2H4zm2 6a2 2 0 012-2h8a2 2 0 012 2v4a2 2 0 01-2 2H8a2 2 0 01-2-2v-4zm6 4a2 2 0 100-4 2 2 0 000 4z"
                      clipRule="evenodd"
                    />
                  </svg>
                </div>
                <span className="font-medium text-gray-700 truncate">
                  {bank}
                </span>
              </div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};
export default BankNameListing;
