// libs
import React, { ReactNode, useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';

// styles
import './FieldWrapper.scss';

// utils
import { formatCamelCase } from '../../../Shared/functions';

type FieldWrapperProps = {
  title: string;
  children: ReactNode;
  id?: number;
  // arrParentKey?: string;
};

const FieldWrapper: React.FC<FieldWrapperProps> = ({ title, children, id }) => {
  const [isOpen, setIsOpen] = useState<boolean>(true);

  return (
    <div
      className={[
        'field-wrapper',
        title === 'Supplier Details' && 'field-wrapper-supplier',
        title === 'Buyer Details' && 'field-wrapper-buyer',
        id && 'stepForm',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <div
        className="position-relative field-titlebx"
        onClick={() => setIsOpen(!isOpen)}
      >
        <h3 className="field-wrapper__title">{formatCamelCase(title)}</h3>
        <button
          className="field-wrapper__toggle"
          onClick={() => setIsOpen(!isOpen)}
        >
          {isOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </button>
      </div>
      {isOpen && <div className="field-wrapper__content">{children}</div>}
    </div>
  );
};
export default FieldWrapper;
