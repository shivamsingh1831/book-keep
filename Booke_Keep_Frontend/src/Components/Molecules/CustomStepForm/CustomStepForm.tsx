// Library
import React, { useState } from 'react';

// Constants
import { CLASS_NAMES } from '../../../Shared/Constants';

// Styles
import './CustomStepForm.scss';

interface StepNavigationProps {
  goNext: () => void;
  goBack: () => void;
}

interface StepConfig {
  title: string;
  component: (props: StepNavigationProps) => React.ReactNode;
}

interface CustomStepFormProps {
  steps: StepConfig[];
}

const CustomStepForm: React.FC<CustomStepFormProps> = ({ steps }) => {
  const [currentStep, setCurrentStep] = useState(0);

  const goNext = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep((prev) => prev + 1);
    }
  };

  const goBack = () => {
    if (currentStep > 0) {
      setCurrentStep((prev) => prev - 1);
    }
  };

  const progressPercent = (currentStep / (steps.length - 1)) * 100;
  const { component } = steps[currentStep];

  return (
    <div className="custom-step-form">
      <div
        className="step-progress"
        style={{ '--progress': `${progressPercent}` } as React.CSSProperties}
      >
        {steps.map((_, index) => (
          <div key={_.title}>
            <div className="step-wrapper" key={_.title}>
              <div
                className={`step-circle ${index === currentStep ? CLASS_NAMES.ACTIVE : ''} ${
                  index < currentStep ? CLASS_NAMES.COMPLETED : ''
                }`}
              />
            </div>
            <div className="step-details">
              <h3 className="step-number">Step {index + 1}</h3>
              <h4 className="step-title">{_.title}</h4>
            </div>
          </div>
        ))}
      </div>

      <div className="step-content">{component({ goNext, goBack })}</div>
    </div>
  );
};

export default CustomStepForm;
export type { StepNavigationProps };
