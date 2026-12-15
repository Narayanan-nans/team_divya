import React, { useCallback, useEffect, useState } from 'react';
import { Cpu, Sparkles, CheckCircle2, AlertTriangle, Globe } from 'lucide-react';
import { DocumentPane } from './components/DocumentPane';
import { BraillePlayerPane } from './components/BraillePlayerPane';
import { HealthResponse, LanguageOption, OcrResponse } from './types';

const BASE_WORD_DURATION_MS = 1400;

const DEFAULT_LANGUAGES: LanguageOption[] = [
  {
    code: 'en',
    name: 'English',
    nativeName: 'English',
    brailleStandard: 'Unified English Braille (UEB Grade-1)',
    speechLang: 'en-US',
    ocrScript: 'bundled',
  },
  {
    code: 'fr',
    name: 'French',
    nativeName: 'Français',
    brailleStandard: 'French Braille (Code Braille Français)',
    speechLang: 'fr-FR',
    ocrScript: 'latin',
  },
  {
    code: 'es',
    name: 'Spanish',
    nativeName: 'Español',
    brailleStandard: 'Spanish Braille (Braille Español)',
    speechLang: 'es-ES',
    ocrScript: 'latin',
  },
  {
    code: 'de',
    name: 'German',
    nativeName: 'Deutsch',
    brailleStandard: 'German Braille (Deutsche Brailleschrift)',
    speechLang: 'de-DE',
    ocrScript: 'latin',
  },
  {
    code: 'hi',
    name: 'Hindi',
    nativeName: 'हिन्दी',
    brailleStandard: 'Bharati Braille (Devanagari)',
    speechLang: 'hi-IN',
    ocrScript: 'hindi',
  },
  {
    code: 'ta',
    name: 'Tamil',
    nativeName: 'தமிழ்',
    brailleStandard: 'Bharati Braille (Tamil)',
    speechLang: 'ta-IN',
    ocrScript: 'tamil',
  },
];

export const App: React.FC = () => {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState(false);

  const [languages, setLanguages] = useState<LanguageOption[]>(DEFAULT_LANGUAGES);
  const [selectedLang, setSelectedLang] = useState<string>('en');

  const [currentFile, setCurrentFile] = useState<File | null>(null);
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
  const activeLangInfo =
    languages.find((l) => l.code === selectedLang) ?? DEFAULT_LANGUAGES[0];

  // Check Flask backend health & load supported languages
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
          if (data.languages && data.languages.length > 0) {
            setLanguages(data.languages);
          }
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

  const runOcrOnFile = useCallback(
    async (file: File, langOverride?: string, keepPreview = false) => {
      const targetLang = langOverride ?? selectedLang;
      setError(null);
      setIsPlaying(false);
      setCurrentIndex(0);
      setOcrData(null);
      setCurrentFile(file);
      setFileName(file.name);

      if (!keepPreview) {
        const previewUrl = URL.createObjectURL(file);
        setImageUrl(previewUrl);
      }
      setIsLoading(true);

      try {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('lang', targetLang);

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
    },
    [selectedLang]
  );

  const handleLoadSample = useCallback(
    async (langOverride?: string) => {
      const targetLang = langOverride ?? selectedLang;
      setError(null);
      setIsLoading(true);
      try {
        const res = await fetch(`/api/sample-image?lang=${encodeURIComponent(targetLang)}`);
        if (!res.ok) throw new Error('Could not load sample document from backend.');
        const blob = await res.blob();
        const sampleFile = new File([blob], `sample_${targetLang}.png`, {
          type: 'image/png',
        });
        await runOcrOnFile(sampleFile, targetLang);
      } catch (err) {
        setIsLoading(false);
        setError(err instanceof Error ? err.message : 'Failed to load sample image.');
      }
    },
    [selectedLang, runOcrOnFile]
  );

  const handleLanguageChange = useCallback(
    (newLang: string) => {
      setSelectedLang(newLang);
      if (!currentFile) return;
      // If a built-in sample is currently loaded, switch to the matching sample for the new language
      if (/^sample_(en|fr|es|de|hi|ta)\.png$/i.test(currentFile.name)) {
        void handleLoadSample(newLang);
      } else {
        void runOcrOnFile(currentFile, newLang, true);
      }
    },
    [currentFile, handleLoadSample, runOcrOnFile]
  );

  const handleSelectSampleLanguage = useCallback(
    (langCode: string) => {
      setSelectedLang(langCode);
      void handleLoadSample(langCode);
    },
    [handleLoadSample]
  );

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

  // Optional Web Speech API audio sync (language-aware)
  useEffect(() => {
    if (!speechEnabled || words.length === 0) return;
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;

    const word = words[currentIndex]?.word;
    if (!word) return;

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(word);
    utterance.lang = ocrData?.speechLang ?? activeLangInfo.speechLang;
    utterance.rate = Math.min(2, Math.max(0.6, speed));
    window.speechSynthesis.speak(utterance);

    return () => {
      window.speechSynthesis.cancel();
    };
  }, [speechEnabled, currentIndex, words, speed, ocrData?.speechLang, activeLangInfo.speechLang]);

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
      if (
        target &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.tagName === 'SELECT')
      ) {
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
            <p>Multi-Language Local CPU OCR to Tactile Braille Simulator</p>
          </div>
        </div>

        <div className="top-bar-right">
          <div className="lang-select-wrapper" title="Select OCR & Braille language">
            <Globe size={14} className="lang-icon" />
            <select
              aria-label="OCR and Braille Language"
              className="lang-select"
              value={selectedLang}
              onChange={(e) => handleLanguageChange(e.target.value)}
              disabled={isLoading}
            >
              {languages.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.name} ({lang.nativeName})
                </option>
              ))}
            </select>
          </div>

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
                <span>{health ? health.engine : 'Connecting...'}</span>
              </>
            )}
          </div>

          <button
            type="button"
            className="btn-accent btn-sm"
            onClick={() => handleLoadSample()}
            disabled={isLoading}
          >
            <Sparkles size={15} />
            <span>Sample ({activeLangInfo.code.toUpperCase()})</span>
          </button>
        </div>
      </header>

      <main className="split-dashboard">
        <DocumentPane
          imageUrl={imageUrl}
          fileName={fileName}
          languages={languages}
          selectedLang={selectedLang}
          activeLanguageLabel={`${activeLangInfo.name} (${activeLangInfo.nativeName})`}
          activeBrailleStandard={activeLangInfo.brailleStandard}
          ocrData={ocrData}
          currentIndex={currentIndex}
          isLoading={isLoading}
          error={error}
          onFileSelected={(file) => runOcrOnFile(file)}
          onLoadSample={() => handleLoadSample()}
          onSelectSampleLanguage={handleSelectSampleLanguage}
          onSelectWord={handleSelectWord}
        />

        <BraillePlayerPane
          words={words}
          brailleStandard={ocrData?.brailleStandard ?? activeLangInfo.brailleStandard}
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
