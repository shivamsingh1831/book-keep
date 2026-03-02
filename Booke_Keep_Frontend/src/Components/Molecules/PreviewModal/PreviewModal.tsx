// Library
import React from 'react';
import Modal from 'react-modal';

// Styles
import './PreviewModal.scss';
// Constants
import { BUTTON } from '../../../Shared/Constants';
import IMAGES from '../../../Shared/Images';

type PreviewModalProps = {
  isOpen: boolean;
  onRequestClose: () => void;
  onOk?: () => void;
  disableOk?: boolean;
  okText?: string;
  closeText?: string;
  showFooter?: boolean;
  children: React.ReactNode;
};

const PreviewModal: React.FC<PreviewModalProps> = ({
  isOpen,
  onRequestClose,
  onOk,
  disableOk,
  okText = 'OK',
  closeText = 'Close',
  showFooter = true,
  children,
}) => {
  return (
    isOpen && (
      <Modal
        isOpen={isOpen}
        onRequestClose={onRequestClose}
        className="preview-modal__content"
        overlayClassName="preview-modal__overlay"
        ariaHideApp={false}
      >
        {/* Close Button */}
        <button onClick={onRequestClose} className="preview-modal__close-btn">
          <img src={IMAGES.closeIcon} alt="close" />
        </button>

        <div className="preview-modal__body">{children}</div>

        {showFooter && (
          <div className="preview-modal__footer">
            <button
              className="preview-modal__button outline-btn"
              onClick={onRequestClose}
              type={BUTTON.BUTTON_TYPE.button}
            >
              {closeText}
            </button>
            {onOk && (
              <button
                disabled={disableOk}
                className="preview-modal__button blue-btn"
                onClick={onOk}
                type={BUTTON.BUTTON_TYPE.button}
              >
                {okText}
              </button>
            )}
          </div>
        )}
      </Modal>
    )
  );
};

export default PreviewModal;
