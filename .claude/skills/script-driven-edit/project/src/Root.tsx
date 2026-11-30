import React from 'react';
import { Composition } from 'remotion';
import { Ad } from './Ad';
import { AdProps } from './types';

const defaults: AdProps = { fps: 30, duration: 5, clips: [], words: [], beats: [] };

export const Root: React.FC = () => (
  <Composition
    id="Ad"
    component={Ad as any}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={150}
    defaultProps={defaults}
    calculateMetadata={({ props }) => ({
      durationInFrames: Math.max(1, Math.round((props as AdProps).duration * (props as AdProps).fps)),
      fps: (props as AdProps).fps,
    })}
  />
);
