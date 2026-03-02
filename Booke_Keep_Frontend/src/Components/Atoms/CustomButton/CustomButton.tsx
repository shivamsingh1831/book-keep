// Library
import { ButtonHTMLAttributes } from 'react';

// Styles
import './CustomButton.scss';

interface CustomButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {}

const CustomButton = ({ children, ...rest }: CustomButtonProps) => {
  return (
    <button className="custom-button" {...rest}>
      {children}
    </button>
  );
};

export default CustomButton;
