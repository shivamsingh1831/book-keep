// import { Navigate } from 'react-router-dom';
import VerifyEmailForm from '../Components/Organisms/Auth/VerifyEmailForm';
import LandingPage from '../Pages/LandingPage';
// import { ROUTES_CONFIG, WILDCARD_ROUTES } from '../Shared/Constants';
import { ROUTES_CONFIG } from '../Shared/Constants';
import { CustomRouter } from './RootRoutes';

export const PUBLIC_ROUTES: Array<CustomRouter> = [
  {
    path: ROUTES_CONFIG.LANDING_PAGE.path,
    element: <LandingPage />,
    title: ROUTES_CONFIG.LANDING_PAGE.title,
  },
  {
    path: `${ROUTES_CONFIG.VERIFY_EMAIL.path}/:token`,
    element: <VerifyEmailForm />,
    title: ROUTES_CONFIG.LANDING_PAGE.title,
  },
  {
    path: `${ROUTES_CONFIG.RESET_PASSWORD.path}/:token`,
    element: <LandingPage isResetPassword />,
    title: ROUTES_CONFIG.LANDING_PAGE.title,
  },
  // {
  //   path: '*',
  //   element: <Navigate to={WILDCARD_ROUTES.PUBLIC} />,
  //   title: 'Rendering wildcard',
  // },
];
