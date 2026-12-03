import React from 'react';
import {AbsoluteFill, Composition, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

// Smoke test for the VEC install: a title that springs in over black (a graphic only - no footage, no grading).
// Render: cd tools/remotion && npx remotion render SmokeTest out/smoketest.mp4
// Add your own compositions here (they stay in tools/remotion/, which is gitignored).
const Title: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 200}});
  return (
    <AbsoluteFill style={{background: 'black', justifyContent: 'center', alignItems: 'center'}}>
      <div style={{color: 'white', fontFamily: 'Helvetica, Arial', fontWeight: 800, fontSize: 120,
        opacity: interpolate(frame, [0, 12], [0, 1], {extrapolateRight: 'clamp'}),
        transform: `translateY(${(1 - s) * 60}px) scale(${0.9 + 0.1 * s})`}}>{text}</div>
    </AbsoluteFill>
  );
};

export const RemotionRoot: React.FC = () => (
  <>
  <Composition id="SmokeTest" component={Title} durationInFrames={48} fps={24} width={1920} height={1080}
    defaultProps={{text: 'VEC x Remotion'}} />
  </>
);
