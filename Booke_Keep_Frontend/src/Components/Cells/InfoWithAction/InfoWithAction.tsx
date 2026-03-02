import React from 'react';

interface InfoWithActionProps {
  heading: string;
  subheading?: string;
  description: string;
  buttonLabel: string;
  onButtonClick: () => void;
}

const InfoWithAction: React.FC<InfoWithActionProps> = ({
  heading,
  subheading,
  description,
  buttonLabel,
  onButtonClick,
}) => {
  return (
    <div className="info-with-action">
      <h1 className="info-heading mb-3">{heading}</h1>
      {subheading && <h2 className="info-subheading">{subheading}</h2>}
      <p className="info-description">{description}</p>
      <div className='custom-button'>
      <button className="wide-btn" onClick={onButtonClick}>
        {buttonLabel}
      </button>
      </div>
    </div>
  );
};

export default InfoWithAction;
