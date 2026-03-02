import Select from 'react-select';
import { useSelector } from 'react-redux';
import { RootState } from '../../../Store';
import { CLEAR, MESSAGES } from '../../../Shared/Constants';

interface SelectCompanyNameProps {
  companyList?: { name: string; guid?: string }[];
  onChange?: (value: { value: string; label: string }) => void;
}

const SelectCompanyName: React.FC<SelectCompanyNameProps> = ({ onChange }) => {
  const companyLists = useSelector(
    (state: RootState) => state.common.companyLists
  );
  const companyName = useSelector(
    (state: RootState) => state.common.companyName
  );

  const handleChange = (
    option: any,
    onChange?: (value: { value: string; label: string }) => void
  ) => {
    if (option && onChange) {
      onChange(option);
    }
  };

  const options =
    companyLists?.map((company) => ({
      value: company.name,
      label: company.name,
    })) || [];

  const selectedValue =
    options.find((opt) => opt.value === companyName) || null;

  return (
    <div className="company-dropdown">
      <Select
        options={options}
        value={selectedValue}
        onChange={(option) => handleChange(option, onChange)}
        placeholder={MESSAGES.COMPANY.SELECT}
        // menuIsOpen={true}
        isClearable={CLEAR.FALSE}
        className="react-select-box"
        classNamePrefix="select"
      />
    </div>
  );
};

export default SelectCompanyName;
