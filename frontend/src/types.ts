export interface BrailleCell {
  char: string;
  label: string;
  unicode: string;
  dots: number[];
  isIndicator: boolean;
}

export interface WordBBox {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface OcrWord {
  index: number;
  word: string;
  unicode: string;
  cells: BrailleCell[];
  confidence: number;
  bbox: WordBBox | null;
}

export interface OcrResponse {
  engine: string;
  processingTimeMs: number;
  imageWidth: number;
  imageHeight: number;
  fullText: string;
  wordCount: number;
  words: OcrWord[];
}

export interface HealthResponse {
  status: string;
  engine: string;
  device: string;
}
