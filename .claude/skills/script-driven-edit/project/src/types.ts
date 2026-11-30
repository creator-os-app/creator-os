export type Clip = { src: string; from: number; to: number; at: number; muted?: boolean };
export type DemoClip = { src: string; s?: number; from?: number; rate?: number };
export type Brand = { logo: string; primary: string; light: string; dark: string; glow: string; bg: string };
export type Word = { t: string; s: number; e: number; hl?: boolean };
export type Beat =
  | { kind: 'label'; s: number; e: number; text: string; emoji?: string }
  | { kind: 'demo'; s: number; e: number; src?: string; clips?: (string | DemoClip)[]; from?: number; rate?: number; full?: boolean; nopip?: boolean }
  | { kind: 'logos'; s: number; e: number; title?: string }
  | { kind: 'channels'; s: number; e: number }
  | { kind: 'stat'; s: number; e: number; from: number; to: number; suffix?: string; caption?: string }
  | { kind: 'end'; s: number; e: number; cta?: string; sub?: string };
export type AdProps = {
  fps: number;
  duration: number;
  clips: Clip[];
  words: Word[];
  beats: Beat[];
  music?: { src: string; volume?: number };
  placeholder?: boolean;
  brand?: Brand;
};
