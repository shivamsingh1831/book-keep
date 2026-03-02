// libs
import React, { useEffect, useState, memo } from 'react';
import { TransformWrapper, TransformComponent } from 'react-zoom-pan-pinch';
import { Document, Page, pdfjs } from 'react-pdf';
import {
  RotateCw,
  RotateCcw,
  RefreshCcw,
  Maximize2,
  Minimize2,
} from 'lucide-react';

// styles
import './FilePreviewer.scss';

// constants
import IMAGES from '../../../Shared/Images';
import { toggleFullscreen } from '../../../Shared/functions';

pdfjs.GlobalWorkerOptions.workerSrc = '/pdf.worker.min.mjs';

type FilePreviewerProps = {
  containerRef?: React.RefObject<HTMLDivElement>;
  isFullscreen?: boolean;
  setIsFullscreen?: (value: boolean) => void;
  isImage: boolean;
  fileUrl: string;
  pageNumber: number;
  setPageNumber: (value: number | ((prev: number) => number)) => void;
  numPages: number;
  setNumPages: (value: number | ((prev: number) => number)) => void;
};

const FilePreviewer: React.FC<FilePreviewerProps> = ({
  isFullscreen,
  containerRef,
  setIsFullscreen,
  fileUrl,
  isImage,
  pageNumber = 0,
  setPageNumber,
  numPages = 0,
  setNumPages,
}) => {
  const [imgSrc, setImgSrc] = useState(IMAGES.Default);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [rotation, setRotation] = useState(0);

  useEffect(() => {
    if (isImage) {
      setImgSrc(fileUrl);
    }
    setRotation(0);
  }, [fileUrl, isImage]);

  const onDocumentLoadSuccess = ({
    numPages: totalPages,
  }: {
    numPages: number;
  }) => {
    setNumPages(totalPages);
    setPageNumber(1);
    setIsLoading(false);
    setError(null);
  };

  const onDocumentLoadError = () => {
    setError('Failed to load PDF. Please check the file URL.');
    setIsLoading(false);
  };

  const onDocumentLoadStart = () => {
    setIsLoading(true);
    setError(null);
  };

  const changePage = (offset: number) => {
    setPageNumber((prevPageNumber) => prevPageNumber + offset);
  };

  const previousPage = () => {
    changePage(-1);
  };

  const nextPage = () => {
    changePage(1);
  };

  return (
    <div className="invoice-preview">
      <TransformWrapper
        initialScale={1}
        minScale={1}
        maxScale={5}
        wheel={{
          smoothStep: 0.05,
          step: 3,
        }}
        doubleClick={{ disabled: true }}
        pinch={{ step: 5 }}
        centerOnInit
      >
        {({ zoomIn, zoomOut, resetTransform }) => {
          return (
            <>
              {/* Optional Controls */}
              <div className="zoom-controls">
                {!isImage && numPages > 1 && (
                  <button
                    onClick={previousPage}
                    disabled={pageNumber <= 1}
                    className="nav-button prevbtn"
                  >
                    <img src={IMAGES.backIcon} alt="prev" />
                  </button>
                )}
                <button
                  className="button-fullscreen"
                  onClick={() => {
                    setIsFullscreen?.(!isFullscreen);
                    if (containerRef) toggleFullscreen?.(containerRef);
                  }}
                >
                  {isFullscreen ? (
                    <Minimize2 size={20} />
                  ) : (
                    <Maximize2 size={20} />
                  )}
                </button>
                <button className="button-zoomin" onClick={() => zoomIn()}>
                  <img src={IMAGES.zoominIcon} alt="+" />
                </button>
                <button className="button-zoomout" onClick={() => zoomOut()}>
                  <img src={IMAGES.zoomoutIcon} alt="-" />
                </button>
                <button
                  className="button-rotate-left"
                  onClick={() => setRotation((prev) => (prev - 90 + 360) % 360)}
                >
                  <RotateCcw size={20} />
                </button>

                <button
                  className="button-rotate-right"
                  onClick={() => setRotation((prev) => (prev + 90) % 360)}
                >
                  <RotateCw size={20} />
                </button>
                <button
                  className="button-reset"
                  onClick={() => resetTransform()}
                >
                  <RefreshCcw size={20} />
                </button>
                {!isImage && numPages > 1 && (
                  <button
                    onClick={nextPage}
                    disabled={pageNumber >= numPages}
                    className="nav-button nextbtn"
                  >
                    <img src={IMAGES.backIcon} alt="next" />
                  </button>
                )}
              </div>

              {/* PDF Navigation Controls */}
              {!isImage && numPages > 0 && (
                <div className="pdf-navigation">
                  <span className="page-info">
                    <strong>
                      {pageNumber} of {numPages}
                    </strong>
                  </span>
                </div>
              )}

              <TransformComponent wrapperClass="zoom-wrapper">
                {isImage ? (
                  <img
                    src={imgSrc}
                    alt="Preview"
                    className="file-previewer-image"
                    style={{ transform: `rotate(${rotation}deg)` }}
                    onError={() => setImgSrc(IMAGES.Default)}
                  />
                ) : (
                  <div
                    className="pdf-container"
                    style={{ transform: `rotate(${rotation}deg)` }}
                  >
                    {(isLoading || !fileUrl) && (
                      <div className="loading-indicator">Loading...</div>
                    )}
                    {!isLoading && error && (
                      <div className="error-message">{error}</div>
                    )}
                    {!isLoading && !error && fileUrl && (
                      <Document
                        key={fileUrl}
                        file={fileUrl}
                        onLoadSuccess={onDocumentLoadSuccess}
                        onLoadError={onDocumentLoadError}
                        onLoadStart={onDocumentLoadStart}
                        className="pdf-document"
                      >
                        <Page
                          pageNumber={pageNumber}
                          className="pdf-page"
                          renderTextLayer={false}
                          renderAnnotationLayer={false}
                        />
                      </Document>
                    )}
                  </div>
                )}
              </TransformComponent>
            </>
          );
        }}
      </TransformWrapper>
    </div>
  );
};

export default memo(FilePreviewer);
