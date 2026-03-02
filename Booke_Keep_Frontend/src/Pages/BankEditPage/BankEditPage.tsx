/* eslint-disable prettier/prettier */
// /* eslint-disable prettier/prettier */
// export const BankEditPage = () => {
//   return (
//     <div>
//       <h1>Bank Edit Page</h1>
//     </div>
//   )
// };

import { useEffect, useRef, useState } from 'react';
import {
  useLocation,
  useNavigate,
  useParams,
} from 'react-router-dom';

import PreviewPageTemplate from '../../Components/Template/PreviewPageTemplate';

import {
  MODAL_MESSAGES,
  ROUTES,
  MESSAGES,
} from '../../Shared/Constants';

import useNotification from '../../Hooks/useNotification';

import { STATUS } from '../../Shared/enum';

import { dummyBankEditData } from './dummyData';

export const BankEditPage = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const notify = useNotification();

  const { bankId } = useParams();

  // const [params] = useSearchParams();

  const [prevBankId, setPrevBankId] = useState<number | null>(null);
  const [nextBankId, setNextBankId] = useState<number | null>(null);

  const [bankData, setBankData] = useState<any>(null);

  const [extractedData, setExtractedData] = useState<any>(null);

  const [isApproved, setIsApproved] = useState(false);

  const [isSubmitDisable, setIsSubmitDisable] = useState(false);

  const [confirmationModal, setConfirmationModal] = useState(false);

  const oldStateRef = useRef<any>(null);

  console.log(isApproved);
  /* -------------------------------- */
  /* Redirect if no id */
  /* -------------------------------- */

  useEffect(() => {
    if (!bankId) {
      navigate(ROUTES.BANK_STATS);
    }
  }, [bankId, navigate]);

  /* -------------------------------- */
  /* Dummy fetch */
  /* -------------------------------- */

  // useEffect(() => {
  //   if (!bankId) return;

  //   const data = dummyBankEditData(Number(bankId));

  //   setBankData(data);

  //   setExtractedData(data.data.data);

  //   oldStateRef.current = JSON.parse(JSON.stringify(data.data.data));

  //   setPrevBankId(data.prevId);

  //   setNextBankId(data.nextId);
  // }, [bankId]);
  // useEffect(()=>{

  // if(!bankId)return;

  // const data=dummyBankEditData(Number(bankId));

  // setBankData(data);

  // setExtractedData(data.data.data);

  // oldStateRef.current=JSON.parse(
  //   JSON.stringify(data.data.data)
  // );

  // setPrevBankId(data.prevId);

  // setNextBankId(data.nextId);

  // },[bankId]);
  useEffect(()=>{

 if(!bankId)return;

 const response=dummyBankEditData(Number(bankId));

 setBankData(response.data);

 setExtractedData(response.data.data);

 oldStateRef.current=JSON.parse(
  JSON.stringify(response.data.data)
 );

 setPrevBankId(response.prevId);

 setNextBankId(response.nextId);

},[bankId]);

  /* -------------------------------- */
  /* Save */
  /* -------------------------------- */

  const handleSave = async () => {
    try {
      console.log('BANK SAVE PAYLOAD', extractedData);

      oldStateRef.current = JSON.parse(JSON.stringify(extractedData));

      notify(MESSAGES.NOTIFICATION.SAVED);

      navigate(`${ROUTES.BANK_STATS}${location.search}`);
    } catch (error) {
      notify(MESSAGES.NOTIFICATION.SOMETHING_WENT_WRONG, {
        type: STATUS.error,
      });
    }
  };

  /* -------------------------------- */
  /* Discard */
  /* -------------------------------- */

  const handleDiscard = () => {
    navigate(`${ROUTES.BANK_STATS}${location.search}`);
  };

  const onCloseModal = () => setConfirmationModal(false);

  const onConfirmModal = () => handleDiscard();

  const handleBack = () => handleDiscard();

  /* -------------------------------- */
  /* Prev Next Navigation */
  /* -------------------------------- */

  // const goPrev = () => {
  //   if (prevBankId) {
  //     navigate(`${ROUTES.BANK_EDIT_PAGE}/${prevBankId}${location.search}`);
  //   }
  // };

  // const goNext = () => {
  //   if (nextBankId) {
  //     navigate(`${ROUTES.BANK_EDIT_PAGE}/${nextBankId}${location.search}`);
  //   }
  // };

  return (
    <PreviewPageTemplate
      isImage={false}
      fileUrl=""
      extractedData={extractedData}
      setExtractedData={setExtractedData}
      oldStateRef={oldStateRef}
      loading={!bankData}
      error={!bankData}
      wholeExtractedData={bankData}
      handleSave={handleSave}
      confirmationModalMsg={MODAL_MESSAGES.EDIT_INVOICE_CONFIRMATION}
      onCloseModal={onCloseModal}
      onConfirmModal={onConfirmModal}
      confirmModal={confirmationModal}
      handleBack={handleBack}
      isSubmitDisable={isSubmitDisable}
      setIsSubmitDisable={setIsSubmitDisable}
      setIsApproved={setIsApproved}
      prevInvoiceId={prevBankId}
      nextInvoiceId={nextBankId}
    />
  );
};

export default BankEditPage;
