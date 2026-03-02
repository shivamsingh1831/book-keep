// Third-party libraries
import React from 'react';
import { Panel, PanelGroup, PanelResizeHandle } from 'react-resizable-panels';

// Styles
import './PreviewWrapper.scss';

type PreviewWrapperProps = {
  left: React.ReactNode;
  right: React.ReactNode;
};

const PreviewWrapper: React.FC<PreviewWrapperProps> = ({ left, right }) => {
  return (
    <div className="two-pane-wrapper">
      <div className="previewbx">
        <div className="paneWrapper">
          <div className="panes panes-new">
            <div className="row g-0">
              <PanelGroup autoSaveId="example" direction="horizontal">
                <Panel defaultSize={30} maxSize={50} minSize={25}>
                  <div className="col-12">
                    <div className="left-pane">{left}</div>
                  </div>
                </Panel>
                <PanelResizeHandle />
                <Panel defaultSize={70} maxSize={75} minSize={50}>
                  <div className="col-12">
                    <div className="right-pane">{right}</div>
                  </div>
                </Panel>
              </PanelGroup>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PreviewWrapper;
