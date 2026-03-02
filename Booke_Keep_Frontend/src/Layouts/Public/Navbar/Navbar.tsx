// Libraries
import { useDispatch, useSelector } from 'react-redux';
import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth0 } from '@auth0/auth0-react';
import { useState } from 'react';

// Services
import Container from 'react-bootstrap/Container';
import Navbar from 'react-bootstrap/Navbar';
import Button from 'react-bootstrap/Button';
import {
  updateAuthTokenRedux,
  updateAuthState,
  setFileUploaded,
  setShowCompany,
  setIp,
  setPortNO,
  setCompanyName,
  setCompanyLists,
  setSocketFiles,
} from '../../../Store/Common';
import { setLoading } from '../../../Store/Loader';
import { RootState } from '../../../Store';

// Components
import CommonModal from '../../../Components/Molecules/CommonModal';
import SelectCompanyName from '../../../Components/Organisms/SelectCompanyName/SelectCompanyName';

// Constants
import {
  BRAND,
  MODAL_MESSAGES,
  ROUTES,
  STRINGS,
  UI_CONSTANTS,
  DEFAULT_AUTH_STATE,
} from '../../../Shared/Constants';
import IMAGES from '../../../Shared/Images';

// Styles
import './navbar.scss';

function NavbarComponent() {
  const [openLogoutModal, setOpenLogoutModal] = useState(false);
  const showCompany = useSelector(
    (state: RootState) => state.common.showCompany
  );
  const isExtensionPage = window.location.hash === '#/chrome-extension';
  const showComapnyList = showCompany && !isExtensionPage;

  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useDispatch();
  const { logout } = useAuth0();

  const token = useSelector((state: RootState) => state.common.token);
  const isAuthenticated = !!token;
  const showUpload =
    location.pathname === ROUTES.LISTING ||
    location.pathname === ROUTES.BANK_STATS;
  const showListing = location.pathname === ROUTES.UPLOAD_INVOICE;

  const navigateToList = () => {
    navigate(ROUTES.LISTING);
  };

  const navigateToBankList = () => {
    navigate(ROUTES.BANK_STATS);
  };

  const onClickListing = () => {
    navigate(ROUTES.UPLOAD_INVOICE, { state: { data: 'invoice' } });
  };

  const onClickBankList = () => {
    navigate(ROUTES.BANK_NAME_LIST);
  };

  const toggleModal = () => {
    setOpenLogoutModal(!openLogoutModal);
  };

  const selectedCompany = (
    selectedOption: { value: string; label: string } | null
  ) => {
    if (selectedOption) {
      dispatch(setCompanyName(selectedOption.value));
    }
  };

  const handleLogout = async () => {
    try {
      dispatch(setLoading(true));
      await logout({
        logoutParams: {
          returnTo: window.location.origin,
        },
      });
      dispatch(setLoading(false));
      dispatch(updateAuthTokenRedux({ token: null }));
      dispatch(updateAuthState(DEFAULT_AUTH_STATE));
      dispatch(setShowCompany(false));
      dispatch(setCompanyName(STRINGS.EMPTY_STRING));
      dispatch(setCompanyLists(''));
      dispatch(setFileUploaded(false));
      dispatch(setIp(''));
      dispatch(setSocketFiles(''));
      dispatch(setPortNO(''));
      toggleModal();
    } catch (error) {
      dispatch(setLoading(false));
    }
  };

  const onClickLogout = () => {
    toggleModal();
  };

  return (
    <Navbar expand="lg" className="">
      <Container fluid>
        <div className="headerWrapper">
          {/* <div onClick={navigateToList} className="brand-name">
            {BRAND.NAME}
            <span>{BRAND.SUFFIX}</span>
          </div> */}
          {/* <div className="brand-name">TestBrand</div> */}
          {/* <div className="navbar-brand">
            Bookeep<span>AI</span>
          </div> */}
          {!isAuthenticated && (
            <div className="navbar-brand">
              {BRAND.NAME}
              <span>{BRAND.SUFFIX}</span>
            </div>
          )}
          <div className="sidebtns ms-auto">
            {showComapnyList && (
              <SelectCompanyName onChange={selectedCompany} />
            )}
            <div className="buttons-header">
              {showListing ? (
                <>
                  <Button
                    className="bookademo d-flex"
                    variant="primary"
                    onClick={navigateToList}
                  >
                    {UI_CONSTANTS.INVOICE_LIST}
                  </Button>
                  <Button
                    className="bookademo d-flex"
                    variant="primary"
                    onClick={navigateToBankList}
                  >
                    {UI_CONSTANTS.BANK_STATS_LIST}
                  </Button>
                </>
              ) : null}
              {showUpload ? (
                <>
                  <Button
                    className="bookademo d-flex"
                    variant="primary"
                    onClick={onClickListing}
                  >
                    <span className="btn-icon me-2">
                      <img src={IMAGES.addIcon} alt="add-icon" />
                    </span>
                    {UI_CONSTANTS.INVOICE}
                  </Button>
                  <Button
                    className="bookademo d-flex"
                    variant="primary"
                    onClick={onClickBankList}
                  >
                    <span className="btn-icon me-2">
                      <img src={IMAGES.addIcon} alt="add-icon" />
                    </span>
                    {UI_CONSTANTS.BANK_STATS}
                  </Button>
                </>
              ) : null}
              {isAuthenticated ? (
                <Button
                  className="bookademo"
                  variant="primary"
                  onClick={onClickLogout}
                >
                  <i>
                    <img src={IMAGES.logoutIcon} />
                  </i>
                  {UI_CONSTANTS.LOGOUT}
                </Button>
              ) : null}
            </div>
          </div>
        </div>
        <CommonModal
          isOpen={openLogoutModal}
          onRequestClose={toggleModal}
          onOk={handleLogout}
          message={MODAL_MESSAGES.LOGOUT_CONFIRMATION}
        />
      </Container>
    </Navbar>
  );
}

export default NavbarComponent;
