import React, { useCallback, useEffect, useState } from 'react';
import { Cpu, Sparkles, CheckCircle2, AlertTriangle } from 'lucide-react';
import { DocumentPane } from './components/DocumentPane';
import { BraillePlayerPane } from './components/BraillePlayerPane';
import { HealthResponse, OcrResponse } from './types';

const BASE_WORD_DURATION_MS = 1400;

export const App: React.FC = () => {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState(false);

  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [ocrData, setOcrData] = useState<OcrResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [currentIndex, setCurrentIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [loop, setLoop] = useState(false);
  const [speechEnabled, setSpeechEnabled] = useState(false);
  const [showDotNumbers, setShowDotNumbers] = useState(false);

  const words = ocrData?.words ?? [];

  // Check Flask backend health
  useEffect(() => {
    let active = true;
    fetch('/api/health')
      .then((res) => {
        if (!res.ok) throw new Error('Health check failed');
        return res.json() as Promise<HealthResponse>;
      })
      .then((data) => {
        if (active) {
          setHealth(data);
          setHealthError(false);
        }
      })
      .catch(() => {
        if (active) setHealthError(true);
      });
    return () => {
      active = false;
    };
  }, []);

  // Revoke object URL when replaced
  useEffect(() => {
    return () => {
      if (imageUrl && imageUrl.startsWith('blob:')) {
        URL.revokeObjectURL(imageUrl);
      }
    };
  }, [imageUrl]);

  const runOcrOnFile = useCallback(async (file: File) => {
    setError(null);
    setIsPlaying(false);
    setCurrentIndex(0);
    setOcrData(null);
    setFileName(file.name);

    const previewUrl = URL.createObjectURL(file);
    setImageUrl(previewUrl);
    setIsLoading(true);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const res = await fetch('/api/ocr', {
        method: 'POST',
        body: formData,
      });

      const payload = await res.json();
      if (!res.ok) {
        throw new Error(payload.error || 'OCR request failed');
      }

      const data = payload as OcrResponse;
      setOcrData(data);
      setCurrentIndex(0);
      if (data.words.length > 0) {
        setIsPlaying(true);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to process image.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  const handleLoadSample = useCallback(async () => {
    setError(null);
    setIsLoading(true);
    try {
      const res = await fetch('/api/sample-image');
      if (!res.ok) throw new Error('Could not load sample document from backend.');
      const blob = await res.blob();
      const sampleFile = new File([blob], 'sample_document.png', { type: 'image/png' });
      await runOcrOnFile(sampleFile);
    } catch (err) {
      setIsLoading(false);
      setError(err instanceof Error ? err.message : 'Failed to load sample image.');
    }
  }, [runOcrOnFile]);

  // Playback timer
  useEffect(() => {
    if (!isPlaying || words.length === 0) return;

    const intervalMs = Math.max(250, Math.round(BASE_WORD_DURATION_MS / speed));
    const timer = window.setTimeout(() => {
      setCurrentIndex((prev) => {
        if (prev < words.length - 1) {
          return prev + 1;
        }
        if (loop) {
          return 0;
        }
        setIsPlaying(false);
        return prev;
      });
    }, intervalMs);

    return () => window.clearTimeout(timer);
  }, [isPlaying, currentIndex, words.length, speed, loop]);

  // Optional Web Speech API audio sync
  useEffect(() => {
    if (!speechEnabled || words.length === 0) return;
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;

    const word = words[currentIndex]?.word;
    if (!word) return;

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(word);
    utterance.rate = Math.min(2, Math.max(0.6, speed));
    window.speechSynthesis.speak(utterance);

    return () => {
      window.speechSynthesis.cancel();
    };
  }, [speechEnabled, currentIndex, words, speed]);

  const handleTogglePlay = useCallback(() => {
    if (words.length === 0) return;
    setIsPlaying((prev) => {
      if (!prev && currentIndex >= words.length - 1) {
        setCurrentIndex(0);
      }
      return !prev;
    });
  }, [words.length, currentIndex]);

  const handlePrev = useCallback(() => {
    setIsPlaying(false);
    setCurrentIndex((prev) => Math.max(0, prev - 1));
  }, []);

  const handleNext = useCallback(() => {
    setIsPlaying(false);
    setCurrentIndex((prev) => Math.min(Math.max(words.length - 1, 0), prev + 1));
  }, [words.length]);

  const handleRestart = useCallback(() => {
    setCurrentIndex(0);
    setIsPlaying(true);
  }, []);

  const handleSeek = useCallback((idx: number) => {
    setCurrentIndex(idx);
  }, []);

  const handleSelectWord = useCallback((idx: number) => {
    setCurrentIndex(idx);
    setIsPlaying(false);
  }, []);

  // Keyboard shortcuts (Space, Left, Right, R)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA')) {
        return;
      }
      if (words.length === 0) return;

      if (e.code === 'Space') {
        e.preventDefault();
        handleTogglePlay();
      } else if (e.code === 'ArrowLeft') {
        e.preventDefault();
        handlePrev();
      } else if (e.code === 'ArrowRight') {
        e.preventDefault();
        handleNext();
      } else if (e.key.toLowerCase() === 'r') {
        e.preventDefault();
        handleRestart();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [words.length, handleTogglePlay, handlePrev, handleNext, handleRestart]);

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div className="brand-group">
          <div className="brand-logo" aria-hidden="true">
            <span>⠿</span>
          </div>
          <div>
            <h1>BrailleVision Studio</h1>
            <p>Local CPU OCR to Tactile Braille Reader Simulator</p>
          </div>
        </div>

        <div className="top-bar-right">
          <div className={`engine-pill ${healthError ? 'offline' : 'online'}`}>
            {healthError ? (
              <>
                <AlertTriangle size={14} />
                <span>Backend Offline</span>
              </>
            ) : (
              <>
                <CheckCircle2 size={14} />
                <Cpu size={14} />
                <span>{health ? health.engine : 'Connecting to CPU OCR...'}</span>
              </>
            )}
          </div>
          <button
            type="button"
            className="btn-accent btn-sm"
            onClick={handleLoadSample}
            disabled={isLoading}
          >
            <Sparkles size={15} />
            <span>Sample Page</span>
          </button>
        </div>
      </header>

      <main className="split-dashboard">
        <DocumentPane
          imageUrl={imageUrl}
          fileName={fileName}
          ocrData={ocrData}
          currentIndex={currentIndex}
          isLoading={isLoading}
          error={error}
          onFileSelected={runOcrOnFile}
          onLoadSample={handleLoadSample}
          onSelectWord={handleSelectWord}
        />

        <BraillePlayerPane
          words={words}
          currentIndex={currentIndex}
          isPlaying={isPlaying}
          speed={speed}
          loop={loop}
          speechEnabled={speechEnabled}
          showDotNumbers={showDotNumbers}
          baseDurationMs={BASE_WORD_DURATION_MS}
          onTogglePlay={handleTogglePlay}
          onPrev={handlePrev}
          onNext={handleNext}
          onRestart={handleRestart}
          onSeek={handleSeek}
          onChangeSpeed={setSpeed}
          onToggleLoop={() => setLoop((l) => !l)}
          onToggleSpeech={() => setSpeechEnabled((s) => !s)}
          onToggleDotNumbers={() => setShowDotNumbers((d) => !d)}
        />
      </main>
    </div>
  );
};

export default App;
