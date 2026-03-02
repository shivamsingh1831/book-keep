// Library
import { Navigate } from 'react-router-dom';

// Components
import Home from '../Pages/UploadInvoice';
import TallySetup from '../Pages/TallySetup';
import InvoiceListPage from '../Pages/InvoiceListPage';
import EditPage from '../Pages/EditPage';
import BankStatsPage from '../Pages/BankStatsPage';
import BankNameListing from '../Pages/BankNameListing/BankNameListing';

// Constants
import { ROUTES_CONFIG, WILDCARD_ROUTES } from '../Shared/Constants';

// Type
import { CustomRouter } from './RootRoutes';
import TallyConnection from '../Pages/TallyConnection';
import { BankEditPage } from '../Pages/BankEditPage/BankEditPage';

export const PRIVATE_ROUTES: Array<CustomRouter> = [
  {
    path: ROUTES_CONFIG.HOMEPAGE.path,
    element: <Home />,
    title: ROUTES_CONFIG.HOMEPAGE.title,
  },
  {
    path: ROUTES_CONFIG.TALLY_SETUP.path,
    element: <TallySetup />,
    title: ROUTES_CONFIG.TALLY_SETUP.title,
  },
  {
    path: ROUTES_CONFIG.LISTING.path,
    element: <InvoiceListPage />,
    title: ROUTES_CONFIG.LISTING.title,
  },
  {
    path: `${ROUTES_CONFIG.EDIT.path}/:invoiceId`,
    element: <EditPage />,
    title: ROUTES_CONFIG.EDIT.title,
  },
  {
    path: ROUTES_CONFIG.CHROME_EXTENSION.path,
    element: <TallyConnection />,
    title: ROUTES_CONFIG.CHROME_EXTENSION.title,
  },
  {
    path: ROUTES_CONFIG.BANK_STATS.path,
    element: <BankStatsPage />,
    title: ROUTES_CONFIG.BANK_STATS.title,
  },
  {
    path: ROUTES_CONFIG.BANK_NAME_LIST.path,
    element: <BankNameListing />,
    title: ROUTES_CONFIG.BANK_NAME_LIST.title,
  },
  {
    path: `${ROUTES_CONFIG.BANK_EDIT_PAGE.path}/:bankId`,
    element: <BankEditPage />,
    title: ROUTES_CONFIG.BANK_EDIT_PAGE.title,
  },
  {
    path: '*',
    element: <Navigate to={WILDCARD_ROUTES.PRIVATE} />,
    title: 'Rendering wildcard',
  },
];
