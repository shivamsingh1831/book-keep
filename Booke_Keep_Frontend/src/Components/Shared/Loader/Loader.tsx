import { useSelector } from 'react-redux';
import { RootState } from '../../../Store';
import './Loader.scss';
import { useEffect, useState } from 'react';

function Loader() {
  const loading = useSelector((state: RootState) => state?.loader?.isLoading);
  const [progress, setProgress] = useState(0);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    let timer: NodeJS.Timeout;

    if (loading) {
      setProgress(0);
      setVisible(true);
      timer = setInterval(() => {
        setProgress((prev) => (prev < 90 ? prev + Math.random() * 10 : prev));
      }, 200);
    } else {
      // Complete and fade out
      setProgress(100);
      timer = setTimeout(() => {
        setVisible(false);
        setProgress(0); // reset
      }, 300); // slight delay for 100% bar to show
    }

    return () => clearInterval(timer);
  }, [loading]);

  return (
    <div
      id="top-progress-bar"
      style={{
        width: `${progress}%`,
        opacity: visible ? 1 : 0,
      }}
    />
  );
}

export default Loader;
