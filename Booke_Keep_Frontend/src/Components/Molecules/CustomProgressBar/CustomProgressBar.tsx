const CustomProgressBar = ({ percentage = '0', showLabel = true }) => {
  return (
    <div className="progress-outer">
      <div className="progress-bar" style={{ width: `${percentage}%` }}>
        {showLabel && <div className="progress-text">{percentage}%</div>}
      </div>
    </div>
  );
};

export default CustomProgressBar;
