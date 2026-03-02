import React from 'react';
import Select from 'react-select';
import { STRINGS } from '../../../Shared/Constants';
import { OCR_TYPE } from '../../../Shared/enum';

interface OptionType {
  value: number;
  label: string;
}

interface TestingOcrTypeProps {
  setOcrType: (value: number) => void;
}

const options: OptionType[] = [
  { value: OCR_TYPE.Surya, label: 'Surya' },
  { value: OCR_TYPE.DocTr, label: 'DocTr' },
];

const TestingOcrType: React.FC<TestingOcrTypeProps> = ({ setOcrType }) => {
  const [selectedOption, setSelectedOption] =
    React.useState<OptionType | null>();
  const handleChange = (selectedOption: OptionType | null) => {
    if (selectedOption) {
      setOcrType(selectedOption.value);
      setSelectedOption(selectedOption);
    }
  };

  return (
    <div className="ocr-type">
      <label htmlFor="ocr-select">{STRINGS.CHOOSE_OCR_TYPE}</label>{' '}
      <Select
        inputId="ocr-select"
        className="ocr-type1"
        options={options}
        onChange={handleChange}
        value={selectedOption}
        placeholder={STRINGS.SELECT_OCR_TYPE}
        defaultValue={options[1]}
      />
    </div>
  );
};

export default TestingOcrType;
