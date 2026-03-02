import { Provider } from 'react-redux';
import { ToastContainer } from 'react-toastify';
import { HashRouter } from 'react-router-dom';
import { HelmetProvider } from 'react-helmet-async';
import { PersistGate } from 'redux-persist/integration/react';
import { ErrorBoundary } from 'react-error-boundary';
import { Suspense } from 'react';
import Modal from 'react-modal';
import { Auth0Provider } from '@auth0/auth0-react';
import { store, persistor } from './Store';
import RootRouter from './Routes/RootRouter';
import { SocketProvider } from './Components/Cells/Socket/SocketContext';

import ErrorFallback from './Components/CustomComponents/ErrorFallback';
import Loader from './Components/Shared/Loader';

import { TOAST_CONFIG } from './Shared/Constants';
import './I18n/config';

import './App.css';
import './Assets/SCSS/main.scss';
import 'bootstrap/dist/css/bootstrap.min.css';
import 'react-toastify/dist/ReactToastify.css';

const baseName = import.meta.env.VITE_BASE_NAME;
Modal.setAppElement('#root');
function App() {
  return (
    <ErrorBoundary fallback={<ErrorFallback />}>
      <Suspense fallback="...Loading">
        <Auth0Provider
          domain={import.meta.env.VITE_AUTH_PROVIDER_DOMAIN}
          clientId={import.meta.env.VITE_AUTH_PROVIDER_CLIENT_ID}
          authorizationParams={{
            redirect_uri: window.location.origin,
          }}
        >
          <ToastContainer limit={TOAST_CONFIG.LIMIT} />
          <Provider store={store}>
            <PersistGate persistor={persistor}>
              <HelmetProvider>
                <HashRouter basename={baseName}>
                  <SocketProvider>
                    <RootRouter />
                  </SocketProvider>
                </HashRouter>
              </HelmetProvider>
            </PersistGate>
            <Loader />
          </Provider>
        </Auth0Provider>
      </Suspense>
    </ErrorBoundary>
  );
}

export default App;
