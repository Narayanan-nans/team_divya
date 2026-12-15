import React, { useEffect, useRef, useState } from 'react';
import {
  Upload,
  FileImage,
  Sparkles,
  Eye,
  EyeOff,
  Loader2,
  Replace,
  AlertCircle,
} from 'lucide-react';
import { LanguageOption, OcrResponse } from '../types';

interface DocumentPaneProps {
  imageUrl: string | null;
  fileName: string | null;
  languages: LanguageOption[];
  selectedLang: string;
  activeLanguageLabel: string;
  activeBrailleStandard: string;
  ocrData: OcrResponse | null;
  currentIndex: number;
  isLoading: boolean;
  error: string | null;
  onFileSelected: (file: File) => void;
  onLoadSample: () => void;
  onSelectSampleLanguage: (langCode: string) => void;
  onSelectWord: (index: number) => void;
}

export const DocumentPane: React.FC<DocumentPaneProps> = ({
  imageUrl,
  fileName,
  languages,
  selectedLang,
  activeLanguageLabel,
  activeBrailleStandard,
  ocrData,
  currentIndex,
  isLoading,
  error,
  onFileSelected,
  onLoadSample,
  onSelectSampleLanguage,
  onSelectWord,
}) => {
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const activeChipRef = useRef<HTMLButtonElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [showAllBoxes, setShowAllBoxes] = useState(false);

  const activeWord = ocrData?.words[currentIndex] ?? null;

  useEffect(() => {
    activeChipRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'nearest',
      inline: 'center',
    });
  }, [currentIndex]);

  const handleFiles = (files: FileList | null) => {
    if (!files || files.length === 0) return;
    onFileSelected(files[0]);
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    handleFiles(e.dataTransfer.files);
  };

  return (
    <section className="pane left-pane" aria-label="Document Upload and Preview">
      <div className="pane-header">
        <div className="pane-title-group">
          <FileImage size={18} className="pane-icon" />
          <h2>Document Page</h2>
          {fileName && <span className="file-pill" title={fileName}>{fileName}</span>}
        </div>
        <div className="pane-actions">
          {imageUrl && ocrData && (
            <button
              type="button"
              className="btn-ghost btn-sm"
              onClick={() => setShowAllBoxes((prev) => !prev)}
              title="Toggle all detected word boxes"
            >
              {showAllBoxes ? <EyeOff size={15} /> : <Eye size={15} />}
              <span>{showAllBoxes ? 'Active Only' : 'All Boxes'}</span>
            </button>
          )}
          {imageUrl && (
            <button
              type="button"
              className="btn-secondary btn-sm"
              onClick={() => fileInputRef.current?.click()}
              disabled={isLoading}
            >
              <Replace size={15} />
              <span>Change Image</span>
            </button>
          )}
        </div>
      </div>

      <input
        ref={fileInputRef}
        type="file"
        accept="image/png,image/jpeg,image/webp,image/bmp,image/tiff"
        className="hidden-input"
        onChange={(e) => {
          handleFiles(e.target.files);
          e.target.value = '';
        }}
      />

      {error && (
        <div className="error-banner" role="alert">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {!imageUrl ? (
        <div
          className={`upload-dropzone ${isDragging ? 'dragging' : ''}`}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => !isLoading && fileInputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              fileInputRef.current?.click();
            }
          }}
        >
          <div className="dropzone-icon-ring">
            <Upload size={32} />
          </div>
          <h3>Upload a Document Page</h3>
          <p>
            Drag &amp; drop any scanned page, book photo, or screenshot here, or click to browse.
            <br />
            Processed <strong>100% locally on CPU</strong> via RapidOCR.
          </p>
          <div className="dropzone-formats">PNG · JPG · WEBP · BMP · TIFF</div>

          <div
            className="dropzone-cta-row"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              type="button"
              className="btn-primary"
              onClick={() => fileInputRef.current?.click()}
              disabled={isLoading}
            >
              <Upload size={16} />
              <span>Select Image</span>
            </button>
            <button
              type="button"
              className="btn-accent"
              onClick={onLoadSample}
              disabled={isLoading}
            >
              <Sparkles size={16} />
              <span>Load Sample Page</span>
            </button>
          </div>

          <div
            className="sample-lang-strip"
            onClick={(e) => e.stopPropagation()}
          >
            <span className="sample-strip-label">Quick Test Samples:</span>
            <div className="sample-lang-pills">
              {languages.map((lang) => (
                <button
                  key={lang.code}
                  type="button"
                  className={`sample-lang-pill ${selectedLang === lang.code ? 'active' : ''}`}
                  onClick={() => onSelectSampleLanguage(lang.code)}
                  disabled={isLoading}
                >
                  {lang.name} ({lang.nativeName})
                </button>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div className="document-workspace">
          <div className="document-viewer-frame">
            {isLoading && (
              <div className="ocr-loading-overlay">
                <Loader2 size={36} className="spin" />
                <p>Running {activeLanguageLabel} CPU OCR model...</p>
                <span>Converting words to {activeBrailleStandard}</span>
              </div>
            )}

            <div className="document-image-wrapper">
              <img
                src={imageUrl}
                alt="Uploaded document page"
                className="document-image"
              />
              {ocrData && showAllBoxes &&
                ocrData.words.map((w) =>
                  w.bbox ? (
                    <button
                      key={w.index}
                      type="button"
                      className={`bbox-overlay ${
                        w.index === currentIndex ? 'bbox-active' : 'bbox-passive'
                      }`}
                      style={{
                        left: `${w.bbox.x * 100}%`,
                        top: `${w.bbox.y * 100}%`,
                        width: `${w.bbox.w * 100}%`,
                        height: `${w.bbox.h * 100}%`,
                      }}
                      onClick={() => onSelectWord(w.index)}
                      title={`Jump to "${w.word}"`}
                    />
                  ) : null
                )}

              {ocrData && !showAllBoxes && activeWord?.bbox && (
                <div
                  className="bbox-overlay bbox-active"
                  style={{
                    left: `${activeWord.bbox.x * 100}%`,
                    top: `${activeWord.bbox.y * 100}%`,
                    width: `${activeWord.bbox.w * 100}%`,
                    height: `${activeWord.bbox.h * 100}%`,
                  }}
                />
              )}
            </div>
          </div>

          <div className="transcript-panel">
            <div className="transcript-header">
              <span>Extracted Words ({ocrData?.wordCount ?? 0})</span>
              {ocrData && (
                <span className="ocr-timing">
                  {ocrData.languageName} · {ocrData.engine}: {ocrData.processingTimeMs} ms
                </span>
              )}
            </div>
            <div className="word-chips-container">
              {ocrData && ocrData.words.length > 0 ? (
                ocrData.words.map((item) => {
                  const isActive = item.index === currentIndex;
                  return (
                    <button
                      key={item.index}
                      ref={isActive ? activeChipRef : null}
                      type="button"
                      className={`word-chip ${isActive ? 'active' : ''}`}
                      onClick={() => onSelectWord(item.index)}
                    >
                      {item.word}
                    </button>
                  );
                })
              ) : (
                <p className="empty-transcript">
                  {isLoading
                    ? 'Detecting text...'
                    : 'No words detected in this image. Try a clearer document page.'}
                </p>
              )}
            </div>
          </div>
        </div>
      )}
    </section>
  );
};
