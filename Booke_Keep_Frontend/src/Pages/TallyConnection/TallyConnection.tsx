import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { SingleValue } from 'react-select';
import * as yup from 'yup';

import {
  useCompanyListMutation,
  useFetchTallyDataMutation,
} from '../../Services/Api/module/auth';

import CustomForm from '../../Components/Molecules/CustomForm';
import { parseCompanyXML } from './helpers/constants';
import {
  CONNECTION_STATUS,
  ROUTES_CONFIG,
  TALLY_ENVELOPE_TEMPLATE,
  TALLY_LABELS,
  SliderConfigData,
  TALLY_MESSAGES,
  TALLY_TYPE,
} from '../../Shared/Constants';
import {
  setCompanyName,
  setCompanyLists,
  setShowCompany,
  setIp,
  setPortNO,
} from '../../Store/Common';
import { RootState } from '../../Store';

// Styling
import './TallyConnection.scss';
import TwoPanelLayout from '../../Components/Template/TwoPanelLayout';

const schema = yup.object().shape({
  tallyIP: yup
    .string()
    .required(TALLY_MESSAGES.TALLY_REQUIRED)
    .matches(/^(\d{1,3}\.){3}\d{1,3}$/, TALLY_MESSAGES.IP_FORMAT),
  portNo: yup
    .number()
    .required(TALLY_MESSAGES.PORT)
    .min(1, TALLY_MESSAGES.PORT_LENGTH),
});

interface OptionType {
  value: string;
  label: string;
}

type ConnectionStatus =
  | (typeof CONNECTION_STATUS)[keyof typeof CONNECTION_STATUS]
  | null;

const TallyConnection = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const [fetchTallyData] = useFetchTallyDataMutation();
  const [postCompanyList] = useCompanyListMutation();

  const ip = useSelector((state: RootState) => state.common.ip);
  const port = useSelector((state: RootState) => state.common.portNo);
  const [connectionStatus, setConnectionStatus] =
    useState<ConnectionStatus>(null);
  const [companyList, setCompanyList] = useState<
    { name: string; startingFrom?: string; guid?: string }[]
  >([]);

  const handleEditClick = async (data: any) => {
    const { tallyIP, portNo } = data as { tallyIP: string; portNo: string };

    try {
      const responseXml = await fetchTallyData({
        ip: tallyIP,
        port: portNo,
        step: TALLY_ENVELOPE_TEMPLATE,
      }).unwrap();

      const parsedCompanies = parseCompanyXML(responseXml);

      setCompanyList(parsedCompanies);
      dispatch(setCompanyLists(parsedCompanies));
      const companyNames = parsedCompanies.map((c) => c.name);
      await postCompanyList({ company: companyNames });
      setConnectionStatus(CONNECTION_STATUS.SUCCESS);
    } catch (e) {
      setConnectionStatus(CONNECTION_STATUS.ERROR);
    }
  };

  const handleCompanySelect = (selectedOption: SingleValue<OptionType>) => {
    if (selectedOption?.value) {
      dispatch(setCompanyName(selectedOption.value));
      dispatch(setShowCompany(true));
      navigate(ROUTES_CONFIG.LISTING.path);
    }
  };
  const addIP = (e: React.ChangeEvent<HTMLInputElement>) => {
    dispatch(setIp(e.target.value));
  };
  const addPort = (e: React.ChangeEvent<HTMLInputElement>) => {
    dispatch(setPortNO(e.target.value));
  };
  const fields = [
    {
      name: TALLY_MESSAGES.TALLY_NAME,
      label: TALLY_LABELS.IP,
      type: TALLY_TYPE.TEXT,
      placeholder: TALLY_MESSAGES.ENTER_IP,
      onchange: addIP,
      defaultValue: ip,
    },
    {
      name: TALLY_MESSAGES.TALLY_PORT,
      label: TALLY_LABELS.PORT,
      type: TALLY_TYPE.NUMBER,
      placeholder: TALLY_MESSAGES.ENTER_PORT,
      onchange: addPort,
      defaultValue: port,
    },
  ];

  return (
    <div className="login-form">
      <TwoPanelLayout
        leftContent={
          <CustomForm
            title={TALLY_LABELS.CONNECT_TALLY}
            schema={schema}
            fields={fields}
            onSubmit={handleEditClick}
            submitBtnText={TALLY_LABELS.SAVE_BUTTON}
            defaultValues={{ tallyIP: ip ?? '', portNo: port ?? '' }}
            connectionStatus={connectionStatus}
            companyList={companyList}
            handleCompanySelect={handleCompanySelect}
          />
        }
        slides={SliderConfigData}
      />
    </div>
  );
};

export default TallyConnection;
