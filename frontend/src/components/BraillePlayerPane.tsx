import React from 'react';
import {
  Play,
  Pause,
  SkipBack,
  SkipForward,
  RotateCcw,
  Repeat,
  Volume2,
  VolumeX,
  Hash,
  Gauge,
  Grip,
} from 'lucide-react';
import { OcrWord } from '../types';
import { BrailleCellView } from './BrailleCellView';

interface BraillePlayerPaneProps {
  words: OcrWord[];
  brailleStandard?: string;
  currentIndex: number;
  isPlaying: boolean;
  speed: number;
  loop: boolean;
  speechEnabled: boolean;
  showDotNumbers: boolean;
  baseDurationMs: number;
  onTogglePlay: () => void;
  onPrev: () => void;
  onNext: () => void;
  onRestart: () => void;
  onSeek: (index: number) => void;
  onChangeSpeed: (speed: number) => void;
  onToggleLoop: () => void;
  onToggleSpeech: () => void;
  onToggleDotNumbers: () => void;
}

const SPEED_OPTIONS = [0.5, 0.75, 1, 1.5, 2];

function formatTime(seconds: number): string {
  const safe = Math.max(0, Math.floor(seconds));
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export const BraillePlayerPane: React.FC<BraillePlayerPaneProps> = ({
  words,
  brailleStandard,
  currentIndex,
  isPlaying,
  speed,
  loop,
  speechEnabled,
  showDotNumbers,
  baseDurationMs,
  onTogglePlay,
  onPrev,
  onNext,
  onRestart,
  onSeek,
  onChangeSpeed,
  onToggleLoop,
  onToggleSpeech,
  onToggleDotNumbers,
}) => {
  const hasWords = words.length > 0;
  const currentWord = hasWords ? words[currentIndex] : null;
  const prevWord = hasWords && currentIndex > 0 ? words[currentIndex - 1] : null;
  const nextWord =
    hasWords && currentIndex < words.length - 1 ? words[currentIndex + 1] : null;

  const stepSeconds = baseDurationMs / speed / 1000;
  const currentSec = hasWords ? currentIndex * stepSeconds : 0;
  const totalSec = hasWords ? Math.max(words.length - 1, 0) * stepSeconds : 0;
  const progressPct =
    hasWords && words.length > 1
      ? (currentIndex / (words.length - 1)) * 100
      : hasWords
      ? 100
      : 0;

  return (
    <section className="pane right-pane" aria-label="Braille Reader Simulation Player">
      <div className="pane-header">
        <div className="pane-title-group">
          <Grip size={18} className="pane-icon accent-icon" />
          <h2>Braille Reader Simulation</h2>
          {hasWords && (
            <span className="status-badge">
              {isPlaying ? 'Playing' : 'Paused'}
            </span>
          )}
        </div>
        <div className="pane-actions">
          <button
            type="button"
            className={`btn-ghost btn-sm ${showDotNumbers ? 'active-toggle' : ''}`}
            onClick={onToggleDotNumbers}
            title="Show Braille dot numbers (1-6)"
          >
            <Hash size={15} />
            <span>Dots 1–6</span>
          </button>
          <button
            type="button"
            className={`btn-ghost btn-sm ${speechEnabled ? 'active-toggle' : ''}`}
            onClick={onToggleSpeech}
            title="Toggle spoken word audio sync"
          >
            {speechEnabled ? <Volume2 size={15} /> : <VolumeX size={15} />}
            <span>Audio</span>
          </button>
        </div>
      </div>

      {/* Main Tactile Display Stage */}
      <div className="braille-stage">
        {!currentWord ? (
          <div className="braille-empty-state">
            <div className="demo-braille-glyphs" aria-hidden="true">
              ⠃⠗⠁⠊⠇⠇⠑
            </div>
            <h3>Ready for Tactile Playback</h3>
            <p>
              Upload a document image on the left (or load the sample page) to watch each
              word animate on the refreshable 6-dot Braille display.
            </p>
          </div>
        ) : (
          <>
            {/* Top metadata strip */}
            <div className="stage-meta-bar">
              <div className="word-counter">
                Word <strong>{currentIndex + 1}</strong> of <strong>{words.length}</strong>
              </div>
              <div className="stage-badges">
                {brailleStandard && (
                  <span className="meta-pill standard-pill">{brailleStandard}</span>
                )}
                <span className="meta-pill">
                  {currentWord.cells.length}{' '}
                  {currentWord.cells.length === 1 ? 'Cell' : 'Cells'}
                </span>
                <span className="meta-pill">
                  OCR {Math.round(currentWord.confidence * 100)}%
                </span>
              </div>
            </div>

            {/* Active word headline + Unicode Braille */}
            <div className="active-word-banner" key={`word-banner-${currentWord.index}`}>
              <div className="active-word-text">{currentWord.word}</div>
              <div className="active-word-unicode" title="Unicode Braille representation">
                {currentWord.unicode}
              </div>
            </div>

            {/* Hardware-inspired Refreshable Braille Cell Rack */}
            <div className="braille-hardware-rack">
              <div className="braille-cells-row" key={`cells-${currentWord.index}`}>
                {currentWord.cells.map((cell, idx) => (
                  <BrailleCellView
                    key={`${currentWord.index}-${idx}`}
                    cell={cell}
                    cellIndex={idx}
                    showDotNumbers={showDotNumbers}
                    wordKey={`${currentWord.index}`}
                  />
                ))}
              </div>
              {isPlaying && (
                <div
                  key={`sweep-${currentWord.index}-${speed}`}
                  className="word-duration-bar"
                  style={{ animationDuration: `${baseDurationMs / speed}ms` }}
                />
              )}
            </div>

            {/* Neighboring Words Context Ribbon */}
            <div className="context-ribbon">
              <button
                type="button"
                className="context-word prev"
                onClick={onPrev}
                disabled={!prevWord}
              >
                <span className="context-label">Previous</span>
                <span className="context-value">{prevWord ? prevWord.word : '—'}</span>
              </button>
              <div className="context-divider" />
              <div className="context-word current">
                <span className="context-label">Current</span>
                <span className="context-value">{currentWord.word}</span>
              </div>
              <div className="context-divider" />
              <button
                type="button"
                className="context-word next"
                onClick={onNext}
                disabled={!nextWord}
              >
                <span className="context-label">Next</span>
                <span className="context-value">{nextWord ? nextWord.word : '—'}</span>
              </button>
            </div>
          </>
        )}
      </div>

      {/* Video-Player-Style Controls Footer */}
      <div className="player-controls-dock">
        {/* Timeline Scrubber */}
        <div className="scrubber-row">
          <span className="time-label">{formatTime(currentSec)}</span>
          <div className="scrubber-track-wrapper">
            <div className="scrubber-track-bg">
              <div
                className="scrubber-track-fill"
                style={{ width: `${progressPct}%` }}
              />
            </div>
            <input
              type="range"
              min={0}
              max={Math.max(words.length - 1, 0)}
              value={hasWords ? currentIndex : 0}
              disabled={!hasWords}
              onChange={(e) => onSeek(Number(e.target.value))}
              className="scrubber-input"
              aria-label="Seek word position"
            />
          </div>
          <span className="time-label">{formatTime(totalSec)}</span>
        </div>

        {/* Transport & Speed Controls */}
        <div className="transport-row">
          <div className="transport-left">
            <button
              type="button"
              className={`icon-btn ${loop ? 'active-icon-btn' : ''}`}
              onClick={onToggleLoop}
              disabled={!hasWords}
              title="Loop playback"
              aria-label="Toggle loop"
            >
              <Repeat size={18} />
            </button>
            <button
              type="button"
              className="icon-btn"
              onClick={onRestart}
              disabled={!hasWords}
              title="Restart from first word (R)"
              aria-label="Restart"
            >
              <RotateCcw size={18} />
            </button>
          </div>

          <div className="transport-center">
            <button
              type="button"
              className="transport-btn"
              onClick={onPrev}
              disabled={!hasWords || currentIndex === 0}
              title="Previous word (Left Arrow)"
              aria-label="Previous word"
            >
              <SkipBack size={20} />
            </button>

            <button
              type="button"
              className="play-pause-btn"
              onClick={onTogglePlay}
              disabled={!hasWords}
              title={isPlaying ? 'Pause (Space)' : 'Play (Space)'}
              aria-label={isPlaying ? 'Pause' : 'Play'}
            >
              {isPlaying ? <Pause size={24} /> : <Play size={24} className="play-icon-offset" />}
            </button>

            <button
              type="button"
              className="transport-btn"
              onClick={onNext}
              disabled={!hasWords || currentIndex >= words.length - 1}
              title="Next word (Right Arrow)"
              aria-label="Next word"
            >
              <SkipForward size={20} />
            </button>
          </div>

          <div className="transport-right">
            <Gauge size={15} className="speed-icon" />
            <div className="speed-selector" role="group" aria-label="Playback speed">
              {SPEED_OPTIONS.map((opt) => (
                <button
                  key={opt}
                  type="button"
                  className={`speed-pill ${speed === opt ? 'active' : ''}`}
                  onClick={() => onChangeSpeed(opt)}
                >
                  {opt}x
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="shortcuts-hint">
          <span><kbd>Space</kbd> Play / Pause</span>
          <span><kbd>←</kbd> <kbd>→</kbd> Previous / Next Word</span>
          <span><kbd>R</kbd> Restart</span>
        </div>
      </div>
    </section>
  );
};
