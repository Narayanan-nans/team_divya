import React from 'react';
import { BrailleCell } from '../types';

interface BrailleCellViewProps {
  cell: BrailleCell;
  cellIndex: number;
  showDotNumbers: boolean;
  wordKey: string;
}

// Standard 6-dot Braille cell layout: left column [1, 2, 3], right column [4, 5, 6]
const LEFT_COL = [1, 2, 3];
const RIGHT_COL = [4, 5, 6];

export const BrailleCellView: React.FC<BrailleCellViewProps> = ({
  cell,
  cellIndex,
  showDotNumbers,
  wordKey,
}) => {
  const activeSet = new Set(cell.dots);

  const renderDot = (dotNum: number) => {
    const isRaised = activeSet.has(dotNum);
    return (
      <div
        key={`${wordKey}-${cellIndex}-d${dotNum}`}
        className={`braille-dot ${isRaised ? 'raised' : 'flat'} ${
          cell.isIndicator && isRaised ? 'indicator-dot' : ''
        }`}
        style={{
          animationDelay: isRaised ? `${cellIndex * 45 + dotNum * 18}ms` : '0ms',
        }}
        title={`Dot ${dotNum}: ${isRaised ? 'Raised' : 'Flat'}`}
      >
        {showDotNumbers && <span className="dot-number">{dotNum}</span>}
      </div>
    );
  };

  return (
    <div
      className={`braille-cell-card ${cell.isIndicator ? 'is-indicator' : ''}`}
      style={{ animationDelay: `${cellIndex * 40}ms` }}
    >
      <div className="braille-matrix" aria-label={`Braille for ${cell.label}`}>
        <div className="braille-col">{LEFT_COL.map(renderDot)}</div>
        <div className="braille-col">{RIGHT_COL.map(renderDot)}</div>
      </div>
      <div className="braille-cell-meta">
        <span className="braille-unicode">{cell.unicode}</span>
        <span className={`braille-char-label ${cell.isIndicator ? 'indicator-label' : ''}`}>
          {cell.label}
        </span>
      </div>
    </div>
  );
};
