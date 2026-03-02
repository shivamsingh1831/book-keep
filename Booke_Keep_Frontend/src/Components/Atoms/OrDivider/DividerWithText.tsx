import './DividerWithText.scss';

type DividerWithTextProps = {
  text?: string;
};
const DividerWithText = ({ text = 'or' }: DividerWithTextProps) => {
  return (
    <div className="common-divider__divider">
      <span className="common-divider__divider-text">{text}</span>
    </div>
  );
};

export default DividerWithText;
