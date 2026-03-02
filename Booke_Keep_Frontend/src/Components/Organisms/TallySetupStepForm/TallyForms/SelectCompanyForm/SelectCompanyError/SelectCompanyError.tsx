import { BUTTON, BUTTON_TEXT } from '../../../../../../Shared/Constants';
import { selectCompanyErrorConfig } from '../helpers/constants';
import './SelectCompanyError.scss';

const SelectCompanyError = () => {
  return (
    <>
      <div className="select-company-error mb-3">
        <h2 className="error-heading">{selectCompanyErrorConfig.heading}</h2>

        <div className="error-container">
          <strong>{selectCompanyErrorConfig.subheading}</strong>
          <p>{selectCompanyErrorConfig.description}</p>

          <p>{selectCompanyErrorConfig.instructionsTitle}</p>
          <ol>
            {selectCompanyErrorConfig.instructions.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ol>

          <p>{selectCompanyErrorConfig.note}</p>
        </div>
      </div>
      <div className="custom-button">
        <button className="wide-btn" type={BUTTON.BUTTON_TYPE.button}>
          {BUTTON_TEXT.GET_STARTED}
        </button>
      </div>
    </>
  );
};

export default SelectCompanyError;
