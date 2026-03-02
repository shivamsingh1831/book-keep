//Libraries
import React, { useEffect, useState, useCallback } from 'react';
import useEmblaCarousel from 'embla-carousel-react';
import type { EmblaOptionsType } from 'embla-carousel';

//Constants
import { CAROUSEL_FEATURES } from '../../../Shared/Constants';

//Styles
import './CustomSlider.scss';

interface CustomSliderProps {
  components: React.ReactNode[];
  settings?: EmblaOptionsType & {
    autoplay?: boolean;
    autoplayDelay?: number;
    speed?: number;
  };
}

const CustomSlider: React.FC<CustomSliderProps> = ({
  components,
  settings,
}) => {
  const {
    autoplay = CAROUSEL_FEATURES.NO_AUTOPLAY,
    autoplayDelay = CAROUSEL_FEATURES.AUTOPLAY_DELAY_MS,
    speed = CAROUSEL_FEATURES.TRANSITION_SPEED_MS,
    ...emblaSettings
  } = settings ?? {};

  const defaultSettings: EmblaOptionsType = {
    loop: CAROUSEL_FEATURES.EMBLA_LOOP,
    align: CAROUSEL_FEATURES.EMBLA_ALIGN,
    ...emblaSettings,
  };

  const [emblaRef, emblaApi] = useEmblaCarousel(defaultSettings);
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [scrollSnaps, setScrollSnaps] = useState<number[]>([]);

  const onSelect = useCallback(() => {
    if (!emblaApi) return;
    setSelectedIndex(emblaApi.selectedScrollSnap());
  }, [emblaApi]);

  const scrollTo = useCallback(
    (index: number) => {
      if (emblaApi) emblaApi.scrollTo(index);
    },
    [emblaApi]
  );

  useEffect(() => {
    if (!emblaApi) return;

    onSelect();
    setScrollSnaps(emblaApi.scrollSnapList());
    emblaApi.on('select', onSelect);
  }, [emblaApi, onSelect]);

  useEffect(() => {
    if (!emblaApi || !autoplay) return;

    const autoplayInterval = setInterval(() => {
      if (!emblaApi) return;
      emblaApi.scrollNext();
    }, autoplayDelay);

    return () => clearInterval(autoplayInterval);
  }, [emblaApi, autoplay, autoplayDelay]);
  const keys = 'slides_';
  const slick_dots = 'slick-dots';
  return (
    <div className="sliderWrapper">
      <div className="embla" ref={emblaRef}>
        <div className="embla__container">
          {components.map((Component, index) => (
            <div className="embla__slide" key={`${keys}${index}`}>
              {Component}
            </div>
          ))}
        </div>
      </div>

      {/* Dots Pagination */}
      <div className="slick-dots">
        {scrollSnaps.map((_,index) => (
          <li
            key={`${slick_dots}${index}`}
            className={index === selectedIndex ? 'slick-active' : ''}
          >
            <button onClick={() => scrollTo(index)} />
          </li>
        ))}
      </div>
    </div>
  );
};

export default CustomSlider;
