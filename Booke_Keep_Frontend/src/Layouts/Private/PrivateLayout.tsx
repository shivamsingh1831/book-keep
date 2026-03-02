import { useState } from 'react';
import { NavLink } from 'react-router-dom';
import { AppLayoutProps } from '../AppLayout.types';
import Navbar from '../Public/Navbar';
import '../Public/PublicLayout.scss';
import IMAGES from '../../Shared/Images';

function PrivateLayout({ children }: Readonly<AppLayoutProps>) {
  const [navExpanded, setNavExpanded] = useState(false);

  return (
    <>
      <div className={`sidebar ${navExpanded ? '' : 'close'}`}>
        <button
          className="toggle-nav"
          type="button"
          onClick={() => setNavExpanded(!navExpanded)}
        >
          <img src={IMAGES.forwardIcon} alt="icon" />
        </button>

        <nav className="sidebar bg-white border-end vh-100 position-fixed p-3">
          {/* Logo */}
          <div className="brand-logo">
            Bookeep<span>AI</span>
          </div>
          <div className="brand-logo-mobile">
            <span>B</span>
          </div>

          {/* Nav Items */}
          <ul className="nav flex-column gap-1">
            <li className="nav-item">
              <NavLink
                to="/listing"
                className={({ isActive }) =>
                  `nav-link d-flex align-items-center gap-2 ${isActive ? 'active' : ''}`
                }
              >
                <i>
                  <img src={IMAGES.invoiceIcon} alt="Invoice" />
                </i>
                Invoice
              </NavLink>
            </li>
            <li className="nav-item">
              <NavLink
                to="/bank-statement"
                className={({ isActive }) =>
                  `nav-link d-flex align-items-center gap-2 ${isActive ? 'active' : ''}`
                }
              >
                <i>
                  <img src={IMAGES.bankStatementIcon} alt="Bank" />
                </i>
                Bank Statement
              </NavLink>
            </li>
          </ul>
        </nav>
      </div>

      <main className="PublicLayout">
        <div className="header">
          <Navbar />
        </div>

        <div className="content">
          <div className="upload-page">{children}</div>
        </div>
      </main>
    </>
  );
}

export default PrivateLayout;
