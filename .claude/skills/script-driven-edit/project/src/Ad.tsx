import React from 'react';
import {
  AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, spring,
  staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import { AdProps, Beat, Brand, Word } from './types';

const FONT = '"Plus Jakarta Sans", system-ui, sans-serif';
// brand theme: set once per frame by <Ad> before children render (Cekat.AI is the default)
const CEKAT: Brand = { logo: 'logo-black.svg', primary: '#1652c8', light: '#5b8cff', dark: '#06102e', glow: '#1d3f9e', bg: '#0b1d5a' };
let BLUE = CEKAT.primary, BLUE_LIGHT = CEKAT.light, NAVY = CEKAT.dark, GLOW = CEKAT.glow, BG = CEKAT.bg, LOGO = CEKAT.logo;
const setTheme = (b: Brand) => { BLUE = b.primary; BLUE_LIGHT = b.light; NAVY = b.dark; GLOW = b.glow; BG = b.bg; LOGO = b.logo; };

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

// 0→1 at s, 1→0 at e, with `ramp` frames of easing on each side
const window01 = (frame: number, fps: number, s: number, e: number, ramp = 8) =>
  interpolate(frame, [s * fps, s * fps + ramp, e * fps - ramp, e * fps], [0, 1, 1, 0], {
    ...clamp, easing: Easing.inOut(Easing.cubic),
  });

const pop = (frame: number, fps: number, s: number, delay = 0) =>
  spring({ frame: frame - s * fps - delay, fps, config: { damping: 12, stiffness: 180, mass: 0.6 } });

/* ---------------- talking head (full screen ↔ picture-in-picture) ---------------- */

const PIP = { x: 48, y: 1190, w: 340, h: 460, r: 40 };

const Head: React.FC<{ props: AdProps }> = ({ props }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  // merge back-to-back demo/b-roll beats so the presenter stays in the corner between them
  const spans = props.beats.filter((b) => b.kind === 'demo').map((b) => [b.s, b.e]).sort((a, b) => a[0] - b[0]);
  const merged: number[][] = [];
  spans.forEach(([s0, e0]) => { const l = merged[merged.length - 1]; if (l && s0 - l[1] < 0.35) l[1] = Math.max(l[1], e0); else merged.push([s0, e0]); });
  const pip = Math.max(0, ...merged.map(([s0, e0]) => window01(frame, fps, s0, e0, 10)));
  const x = interpolate(pip, [0, 1], [0, PIP.x]);
  const y = interpolate(pip, [0, 1], [0, PIP.y]);
  const w = interpolate(pip, [0, 1], [1080, PIP.w]);
  const h = interpolate(pip, [0, 1], [1920, PIP.h]);
  const r = interpolate(pip, [0, 1], [0, PIP.r]);
  const idx = props.clips.findIndex((c) => t >= c.at && t < c.at + (c.to - c.from));
  // alternate punch-in on every cut, like hand-edited UGC ads
  const zoom = idx % 2 === 1 ? 1.12 : 1.0;
  const hide = Math.max(0, ...props.beats.filter((b) => b.kind === 'demo' && (b as any).nopip).map((b) => window01(frame, fps, b.s, b.e, 6)));
  const endDim = Math.max(0, ...props.beats.filter((b) => b.kind === 'logos').map((b) => window01(frame, fps, b.s, b.e)));
  return (
    <div style={{
      position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: r, overflow: 'hidden',
      boxShadow: pip > 0.01 ? `0 20px 60px rgba(0,0,0,${0.5 * pip}), 0 0 0 ${6 * pip}px rgba(255,255,255,0.9)` : undefined,
      zIndex: 2, background: '#111', opacity: 1 - hide,
    }}>
      {props.clips.map((c, i) => (
        <Sequence key={i} from={Math.round(c.at * fps)} durationInFrames={Math.max(1, Math.round((c.to - c.from) * fps))} layout="none">
          {props.placeholder ? (
            <Placeholder line={i} />
          ) : (
            <OffthreadVideo
              src={staticFile(c.src)}
              muted={c.muted}
              startFrom={Math.round(c.from * fps)}
              style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})` }}
            />
          )}
        </Sequence>
      ))}
      <AbsoluteFill style={{ background: `rgba(6,16,46,${0.55 * endDim})` }} />
    </div>
  );
};

const Placeholder: React.FC<{ line: number }> = ({ line }) => (
  <AbsoluteFill style={{
    background: `linear-gradient(160deg, hsl(${200 + line * 25},35%,32%), hsl(${230 + line * 25},40%,14%))`,
    alignItems: 'center', justifyContent: 'center',
  }}>
    <div style={{ fontFamily: FONT, color: 'rgba(255,255,255,0.35)', fontSize: 64, fontWeight: 800, textAlign: 'center' }}>
      YOUR FOOTAGE<br />take {line + 1}
    </div>
  </AbsoluteFill>
);

/* ---------------- product demo scene ---------------- */

const DemoScene: React.FC<{ beat: Extract<Beat, { kind: 'demo' }> }> = ({ beat }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = window01(frame, fps, beat.s, beat.e, beat.full ? 4 : 10);
  const enter = pop(frame, fps, beat.s, 4);
  // clips: plain paths share the beat equally; {src, s} clips start at their own time (set by make_edl)
  const raw = (beat.clips ?? (beat.src ? [beat.src] : [])).map((c) => (typeof c === 'string' ? { src: c } : c));
  const items = raw.map((c, i) => ({
    ...c,
    s: c.s ?? beat.s + (i * (beat.e - beat.s)) / Math.max(1, raw.length),
  }));
  const videos = items.map((c, i) => {
    const end = i + 1 < items.length ? items[i + 1].s : beat.e;
    return (
      <Sequence key={i} from={Math.round(c.s * fps)} durationInFrames={Math.max(1, Math.round((end - c.s) * fps))} layout="none">
        <OffthreadVideo muted src={staticFile(c.src)} startFrom={Math.round((c.from ?? beat.from ?? 0) * fps)} playbackRate={c.rate ?? beat.rate ?? 1}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: beat.full ? 'center' : 'top' }} />
      </Sequence>
    );
  });
  if (beat.full) {
    // full-bleed b-roll with a slow push-in; presenter drops to picture-in-picture
    const zoom = interpolate(frame, [beat.s * fps, beat.e * fps], [1.0, 1.08], clamp);
    return (
      <AbsoluteFill style={{ opacity: o, zIndex: 1, overflow: 'hidden' }}>
        <AbsoluteFill style={{ transform: `scale(${zoom})` }}>{videos}</AbsoluteFill>
        <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, transparent 25%, transparent 55%, rgba(0,0,0,0.55) 100%)' }} />
      </AbsoluteFill>
    );
  }
  const pw = 640, ph = 1228;
  return (
    <AbsoluteFill style={{ opacity: o, zIndex: 1 }}>
      <AbsoluteFill style={{ background: `radial-gradient(1200px 900px at 50% 35%, ${GLOW} 0%, ${BG} 35%, ${NAVY} 75%)` }} />
      <AbsoluteFill style={{ background: `radial-gradient(600px 400px at 50% 30%, ${BLUE_LIGHT}59, transparent 70%)` }} />
      <div style={{
        position: 'absolute', left: (1080 - pw) / 2 + 60, top: 210, width: pw, height: ph,
        transform: `translateY(${(1 - enter) * 160}px) scale(${0.9 + 0.1 * enter}) rotate(${(1 - enter) * -3}deg)`,
        borderRadius: 78, padding: 16, background: 'linear-gradient(145deg,#e9eefc,#aab6d8)',
        boxShadow: `0 50px 120px rgba(0,0,0,0.55), 0 0 80px ${BLUE_LIGHT}59`,
      }}>
        <div style={{ width: '100%', height: '100%', borderRadius: 64, overflow: 'hidden', background: '#000', position: 'relative' }}>
          {videos}
          <div style={{ position: 'absolute', top: 14, left: '50%', marginLeft: -80, width: 160, height: 40, borderRadius: 20, background: '#0a0a0a' }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- pop-up label ---------------- */

const Label: React.FC<{ beat: Extract<Beat, { kind: 'label' }>; inDemo: boolean }> = ({ beat, inDemo }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < beat.s * fps || frame > beat.e * fps) return null;
  const p = pop(frame, fps, beat.s);
  const out = interpolate(frame, [beat.e * fps - 6, beat.e * fps], [1, 0], clamp);
  const words = beat.text.split(' ');
  const last = words.pop();
  return (
    <div style={{
      position: 'absolute', left: 0, right: 0, top: inDemo ? 120 : 250, display: 'flex', justifyContent: 'center', zIndex: 5,
      opacity: out, transform: `scale(${(0.5 + 0.5 * p) * (0.8 + 0.2 * out)}) rotate(${-3 + (1 - p) * -6}deg)`,
    }}>
      <div style={{
        display: 'flex', alignItems: 'center', gap: 18, padding: '22px 40px', borderRadius: 32,
        background: 'linear-gradient(180deg,#ffffff,#eef2ff)', fontFamily: FONT, fontWeight: 800, fontSize: 64,
        color: NAVY, boxShadow: '0 18px 50px rgba(6,16,46,0.45), inset 0 -4px 0 rgba(22,82,200,0.15)',
        letterSpacing: -1,
      }}>
        {beat.emoji ? <span style={{ fontSize: 62 }}>{beat.emoji}</span> : null}
        <span>
          {words.join(' ')}{words.length ? ' ' : ''}
          <span style={{ background: `linear-gradient(90deg,${BLUE},${BLUE_LIGHT})`, WebkitBackgroundClip: 'text', color: 'transparent' }}>{last}</span>
        </span>
      </div>
    </div>
  );
};

/* ---------------- channel icons ---------------- */

const CHANNELS = [
  { icon: 'whatsapp', bg: '#25D366', name: 'WhatsApp' },
  { icon: 'instagram', bg: 'linear-gradient(45deg,#f9ce34,#ee2a7b,#6228d7)', name: 'Instagram' },
  { icon: 'tiktok', bg: '#000', name: 'TikTok' },
];

const Channels: React.FC<{ beat: Extract<Beat, { kind: 'channels' }> }> = ({ beat }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < beat.s * fps || frame > beat.e * fps) return null;
  const out = interpolate(frame, [beat.e * fps - 6, beat.e * fps], [1, 0], clamp);
  return (
    <div style={{ position: 'absolute', top: 230, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 44, zIndex: 5, opacity: out }}>
      {CHANNELS.map((c, i) => {
        const p = pop(frame, fps, beat.s, i * 5);
        return (
          <div key={c.icon} style={{
            width: 190, height: 190, borderRadius: 52, background: c.bg, display: 'flex', alignItems: 'center', justifyContent: 'center',
            transform: `scale(${p}) translateY(${(1 - p) * 60}px) rotate(${(i - 1) * 6 * p}deg)`,
            boxShadow: '0 20px 50px rgba(0,0,0,0.45), 0 0 0 6px rgba(255,255,255,0.95)',
          }}>
            <Img src={staticFile(`icons/${c.icon}.svg`)} style={{ width: 110, height: 110, filter: 'invert(1)' }} />
          </div>
        );
      })}
    </div>
  );
};

/* ---------------- customer logos ---------------- */

const LOGOS = ['siloam', 'jago', 'pln', 'telkom-university', 'asuransi-sinarmas', 'mnc', 'aice', 'realfood', 'kb-insurance', 'tiki-logo', 'klik-indogrosir', 'euromedica'];

const Logos: React.FC<{ beat: Extract<Beat, { kind: 'logos' }> }> = ({ beat }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < beat.s * fps || frame > beat.e * fps) return null;
  const p = pop(frame, fps, beat.s);
  const out = interpolate(frame, [beat.e * fps - 6, beat.e * fps], [1, 0], clamp);
  return (
    <div style={{ position: 'absolute', top: 260, left: 70, right: 70, zIndex: 5, opacity: out, transform: `scale(${0.85 + 0.15 * p})` }}>
      <div style={{ background: '#fff', borderRadius: 48, padding: '48px 44px', boxShadow: '0 30px 80px rgba(0,0,0,0.5)' }}>
        <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 60, color: NAVY, textAlign: 'center', letterSpacing: -1 }}>
          <span style={{ color: BLUE }}>3,000+</span> businesses
        </div>
        <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 36, color: '#55607a', textAlign: 'center', marginTop: 6, marginBottom: 34 }}>
          {beat.title ?? 'across Asia already use Cekat.AI'}
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '34px 30px', alignItems: 'center' }}>
          {LOGOS.map((l, i) => {
            const q = pop(frame, fps, beat.s, 4 + i * 2);
            return (
              <div key={l} style={{ height: 80, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${q})`, opacity: q }}>
                <Img src={staticFile(`logos/${l}.webp`)} style={{ maxHeight: 80, maxWidth: '100%', objectFit: 'contain' }} />
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

/* ---------------- big stat ---------------- */

const Stat: React.FC<{ beat: Extract<Beat, { kind: 'stat' }> }> = ({ beat }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < beat.s * fps || frame > beat.e * fps) return null;
  const p = pop(frame, fps, beat.s);
  const out = interpolate(frame, [beat.e * fps - 6, beat.e * fps], [1, 0], clamp);
  const n = interpolate(frame, [beat.s * fps + 8, beat.s * fps + 38], [beat.from, beat.to], { ...clamp, easing: Easing.out(Easing.cubic) });
  const suffix = beat.suffix ?? '%';
  return (
    <div style={{ position: 'absolute', top: 230, left: 0, right: 0, display: 'flex', justifyContent: 'center', zIndex: 5, opacity: out, transform: `scale(${0.6 + 0.4 * p})` }}>
      <div style={{ background: '#fff', borderRadius: 48, padding: '36px 60px', boxShadow: '0 30px 80px rgba(0,0,0,0.5)', textAlign: 'center' }}>
        <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 150, letterSpacing: -4, color: NAVY, lineHeight: 1 }}>
          <span style={{ color: '#9aa3b8', fontSize: 110 }}>{beat.from}{suffix}</span>
          <span style={{ color: '#9aa3b8', fontSize: 100, margin: '0 18px' }}>→</span>
          <span style={{ background: `linear-gradient(90deg,${BLUE},${BLUE_LIGHT})`, WebkitBackgroundClip: 'text', color: 'transparent' }}>
            {Math.round(n)}{suffix}+
          </span>
        </div>
        {beat.caption ? (
          <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 40, color: '#55607a', marginTop: 14 }}>{beat.caption}</div>
        ) : null}
      </div>
    </div>
  );
};

/* ---------------- end card ---------------- */

const End: React.FC<{ beat: Extract<Beat, { kind: 'end' }> }> = ({ beat }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < beat.s * fps) return null;
  const p = pop(frame, fps, beat.s);
  const q = pop(frame, fps, beat.s, 8);
  const pulse = 1 + 0.035 * Math.sin((frame - beat.s * fps) / 5);
  return (
    <>
      <div style={{ position: 'absolute', top: 230, left: 0, right: 0, display: 'flex', justifyContent: 'center', zIndex: 5, transform: `scale(${0.4 + 0.6 * p}) rotate(${(1 - p) * -8 - 2}deg)` }}>
        <div style={{ background: '#fff', borderRadius: 44, padding: '40px 64px', boxShadow: '0 30px 80px rgba(0,0,0,0.45)' }}>
          <Img src={staticFile(LOGO)} style={{ width: 560 }} />
        </div>
      </div>
      <div style={{ position: 'absolute', top: 960, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 6, opacity: q, transform: `translateY(${(1 - q) * 80}px)` }}>
        <div style={{
          fontFamily: FONT, fontWeight: 800, fontSize: 58, color: '#fff', background: `linear-gradient(90deg,${BLUE},${BLUE_LIGHT})`,
          padding: '30px 64px', borderRadius: 999, transform: `scale(${pulse})`, boxShadow: '0 20px 60px rgba(22,82,200,0.6)',
        }}>
          {beat.cta ?? 'Start your free trial'}
        </div>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 40, color: '#fff', marginTop: 24, textShadow: '0 3px 12px rgba(0,0,0,0.7)' }}>
          {beat.sub ?? '14 days free · Link in caption 👇'}
        </div>
      </div>
    </>
  );
};

/* ---------------- captions ---------------- */

type Phrase = { words: Word[]; s: number; e: number };

const toPhrases = (words: Word[]): Phrase[] => {
  const out: Phrase[] = [];
  let cur: Word[] = [];
  const flush = () => { if (cur.length) out.push({ words: cur, s: cur[0].s, e: cur[cur.length - 1].e }); cur = []; };
  words.forEach((w, i) => {
    const prev = words[i - 1];
    if (cur.length && (w.s - prev.e > 0.35 || cur.length >= 3 || cur.some((c) => c.hl) || (w.hl && cur.length >= 2))) flush();
    cur.push(w);
    if (/[.,!?…]$/.test(w.t)) flush();
  });
  flush();
  // keep each phrase on screen until the next one starts (max +0.6s)
  out.forEach((p, i) => { const next = out[i + 1]; p.e = Math.min(next ? next.s : p.e + 0.6, p.e + 0.6); });
  return out;
};

const Captions: React.FC<{ words: Word[]; hideAt?: number; lowerAt?: number }> = ({ words, hideAt, lowerAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const phrases = React.useMemo(() => toPhrases(words), [words]);
  const ph = phrases.find((p) => t >= p.s && t < p.e);
  if (!ph || (hideAt !== undefined && t >= hideAt)) return null;
  return (
    <div style={{ position: 'absolute', left: 100, right: 100, top: lowerAt !== undefined && t >= lowerAt ? 1340 : 1240, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'baseline', columnGap: 22, zIndex: 7 }}>
      {ph.words.filter((w) => w.s <= t + 0.02).map((w, i) => {
        const p = pop(frame, fps, w.s);
        const active = t >= w.s && t < w.e + 0.05;
        const text = w.t.replace(/[,.]$/, '');
        if (w.hl) {
          return (
            <span key={i} style={{
              fontFamily: FONT, fontWeight: 800, fontSize: 150, letterSpacing: -4, lineHeight: 1.05, width: '100%', textAlign: 'center',
              background: `linear-gradient(180deg,#ffffff,${BLUE_LIGHT} 45%,${BLUE})`, WebkitBackgroundClip: 'text', color: 'transparent',
              filter: 'drop-shadow(0 6px 0 rgba(6,16,46,0.9)) drop-shadow(0 0 30px rgba(91,140,255,0.6))',
              transform: `scale(${0.6 + 0.4 * p})`, display: 'inline-block',
            }}>{text.toLowerCase()}</span>
          );
        }
        return (
          <span key={i} style={{
            fontFamily: FONT, fontWeight: 800, fontSize: 72, letterSpacing: -1, color: active ? '#fff' : 'rgba(255,255,255,0.92)',
            textShadow: '0 4px 0 rgba(0,0,0,0.55), 0 0 24px rgba(0,0,0,0.5)', display: 'inline-block',
            transform: `scale(${(0.7 + 0.3 * p) * (active ? 1.06 : 1)}) translateY(${(1 - p) * 20}px)`,
          }}>{text}</span>
        );
      })}
    </div>
  );
};

/* ---------------- composition ---------------- */

export const Ad: React.FC<AdProps> = (props) => {
  setTheme(props.brand ?? CEKAT);
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const demos = props.beats.filter((b) => b.kind === 'demo') as Extract<Beat, { kind: 'demo' }>[];
  const inDemo = demos.some((d) => t >= d.s && t < d.e);
  return (
    <AbsoluteFill style={{ background: NAVY }}>
      {demos.map((d, i) => <DemoScene key={i} beat={d} />)}
      <Head props={props} />
      {props.beats.map((b, i) => {
        switch (b.kind) {
          case 'label': return <Label key={i} beat={b} inDemo={inDemo} />;
          case 'channels': return <Channels key={i} beat={b} />;
          case 'logos': return <Logos key={i} beat={b} />;
          case 'stat': return <Stat key={i} beat={b} />;
          case 'end': return <End key={i} beat={b} />;
          default: return null;
        }
      })}
      <Captions words={props.words} lowerAt={(props.beats.find((b) => b.kind === 'end') as any)?.s} />
      {props.music ? <Audio src={staticFile(props.music.src)} volume={props.music.volume ?? 0.12} /> : null}
    </AbsoluteFill>
  );
};
