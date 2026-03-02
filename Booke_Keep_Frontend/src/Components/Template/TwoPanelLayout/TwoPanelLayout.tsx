// TwoPanelLayout.tsx
import '../../../Pages/LandingPage/LandingPage.scss';
import CustomSlider from '../../Molecules/CustomSlider';

//Constants
import { CAROUSEL_FEATURES } from '../../../Shared/Constants';

interface SlideContent {
  title: string;
  subtitle?: string;
  details?: string;
}

interface TwoPanelLayoutProps {
  leftContent: React.ReactNode;
  slides: SlideContent[];
}
const sliderSettings = {
  loop: CAROUSEL_FEATURES.EMBLA_LOOP,
  align: CAROUSEL_FEATURES.EMBLA_ALIGN,
  autoplay: CAROUSEL_FEATURES.AUTOPLAY,
  autoplayDelay: CAROUSEL_FEATURES.AUTOPLAY_DELAY_MS,
  speed: CAROUSEL_FEATURES.TRANSITION_SPEED_MS,
} as any;

const TwoPanelLayout = ({ leftContent, slides }: TwoPanelLayoutProps) => {
  const components = slides.map((slide) => (
    <div key={slide.title} className="right-panel-content">
      <h1>{slide.title}</h1>
      {slide.subtitle && <h2>{slide.subtitle}</h2>}
      {slide.details && <p>{slide.details}</p>}
    </div>
  ));

  return (
    <div className="landing-wrapper authentication-page">
      <div className="overlay">
        <div className="left-panel">
          <div className="form-container">{leftContent}</div>
        </div>
        <div className="right-panel">
          <div className="bg-overlay" />
          <div>
            <CustomSlider components={components} settings={sliderSettings} />
          </div>
        </div>
      </div>
    </div>
  );
};

export default TwoPanelLayout;
