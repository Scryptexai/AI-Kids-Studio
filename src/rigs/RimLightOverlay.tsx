import React from "react";

/**
 * RIM LIGHTING — subtle 1-2px warm outer glow (#F2994A, opacity 30-50%)
 * on silhouette edges facing the light source. Applied on close-up
 * shots where silhouettes overlap, so shapes stay readable.
 */

export const RimLightOverlay: React.FC<{
  frame: number;
  stageX: number;
  stageY: number;
  scale: number;
  cameraScale: number;
  enabled: boolean;
}> = ({frame, stageX, stageY, scale, cameraScale, enabled}) => {
  if (!enabled) return null;

  // Gentle flicker on the rim so it feels lamp-lit.
  const flick = 0.35 + Math.sin(frame * 0.4) * 0.08 + Math.sin(frame * 0.9) * 0.04;

  return (
    <svg
      width={200 * scale * cameraScale}
      height={360 * scale * cameraScale}
      viewBox="0 0 200 360"
      style={{
        position: "absolute",
        left: stageX - 100 * scale * cameraScale,
        top: stageY - 360 * scale * cameraScale,
        overflow: "visible",
        pointerEvents: "none",
      }}
    >
      <defs>
        <filter id="rim-glow" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="3" />
        </filter>
      </defs>
      <g filter="url(#rim-glow)" opacity={flick}>
        {/* edge strokes facing the light (right side / shoulders) */}
        <g stroke="#F2994A" strokeWidth="2.5" fill="none" strokeLinecap="round">
          <path d="M124 108 Q132 100 134 118" />
          <path d="M128 120 L138 210" />
          <path d="M122 126 L138 182" />
          <path d="M116 210 L122 320" />
        </g>
      </g>
    </svg>
  );
};
