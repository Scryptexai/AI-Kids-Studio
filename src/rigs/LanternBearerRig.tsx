import React from "react";

/**
 * MODULAR PUPPET RIG — "lantern-bearer" (React mirror of assets/rigs/lantern-bearer.svg)
 *
 * Hierarchy with explicit pivot points (transform-origin), per spec:
 *   root -> torso (breathing) -> head / arms / legs
 *
 * All silhouette fill: #080605. Visual anchors #F4F0E8: white hair + book.
 * This component is the animated source of truth; the .svg file in
 * /assets/rigs is the static reference export.
 */

const FILL = "#080605";
const ANCHOR = "#F4F0E8";

export interface PuppetRigProps {
  frame: number;
  /** stage position of the rig's feet center */
  stageX: number;
  stageY: number;
  scale: number;
  /** camera push-in factor applied by the composer */
  cameraScale: number;
}

export const LanternBearerRig: React.FC<PuppetRigProps> = ({
  frame,
  stageX,
  stageY,
  scale,
  cameraScale,
}) => {
  const total = scale * cameraScale;
  return (
    <svg
      width={200 * total}
      height={360 * total}
      viewBox="0 0 200 360"
      style={{
        overflow: "visible",
        position: "absolute",
        left: stageX - 100 * total,
        top: stageY - 360 * total,
      }}
    >
      <defs>
        <linearGradient id="rb-book-glow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={ANCHOR} />
          <stop offset="1" stopColor="#C9C2B4" />
        </linearGradient>
      </defs>

      {/* ===== ROOT ===== */}
      <g id="root">
        {/* ===== TORSO: breathing scale, pivot at hips ===== */}
        <g
          id="torso"
          style={{
            transform: `scale(${1 + Math.sin((frame / 120) * Math.PI * 2) * 0.012})`,
            transformOrigin: "100px 210px",
          }}
        >
          {/* torso silhouette */}
          <path d="M70 120 Q100 108 130 120 L138 210 Q100 224 62 210 Z" fill={FILL} />

          {/* ===== HEAD: pivot at neck, tilt -8..+8deg ===== */}
          <g
            id="head"
            style={{
              transform: `rotate(${headTilt(frame)}deg)`,
              transformOrigin: "100px 120px",
            }}
          >
            <rect x="94" y="104" width="12" height="20" rx="4" fill={FILL} />
            <path d="M76 104 Q100 78 124 104 Q126 118 100 122 Q74 118 76 104 Z" fill={FILL} />
            {/* white hair — VISUAL ANCHOR (kind="hair") */}
            <path d="M74 102 Q70 74 100 66 Q130 74 126 102 Q118 92 100 92 Q82 92 74 102 Z" fill={ANCHOR} />
          </g>

          {/* ===== ARM UPPER LEFT: pivot at shoulder ===== */}
          <g
            id="arm-upper-L"
            style={{
              transform: `rotate(${armSway(frame)}deg)`,
              transformOrigin: "78px 126px",
            }}
          >
            <path d="M78 126 L62 182" stroke={FILL} strokeWidth="14" strokeLinecap="round" fill="none" />
            {/* ===== ARM LOWER LEFT: pivot at elbow ===== */}
            <g id="arm-lower-L" style={{transformOrigin: "62px 182px"}}>
              <path d="M62 182 L50 232" stroke={FILL} strokeWidth="12" strokeLinecap="round" fill="none" />
              <circle cx="50" cy="234" r="7" fill={FILL} />
            </g>
          </g>

          {/* ===== ARM UPPER RIGHT: holds the lantern ===== */}
          <g
            id="arm-upper-R"
            style={{
              transform: `rotate(${-armSway(frame) * 0.7}deg)`,
              transformOrigin: "122px 126px",
            }}
          >
            <path d="M122 126 L138 182" stroke={FILL} strokeWidth="14" strokeLinecap="round" fill="none" />
            {/* ===== ARM LOWER RIGHT: pivot at elbow ===== */}
            <g id="arm-lower-R" style={{transformOrigin: "138px 182px"}}>
              <path d="M138 182 L150 232" stroke={FILL} strokeWidth="12" strokeLinecap="round" fill="none" />
              <circle cx="150" cy="234" r="7" fill={FILL} />
              <line x1="150" y1="227" x2="150" y2="258" stroke={FILL} strokeWidth="3" />
            </g>
          </g>

          {/* ===== LEG LEFT: pivot at hip, slow walk ===== */}
          <g
            id="leg-L"
            style={{
              transform: `rotate(${-legSwing(frame)}deg)`,
              transformOrigin: "84px 210px",
            }}
          >
            <path d="M84 210 L80 320" stroke={FILL} strokeWidth="16" strokeLinecap="round" fill="none" />
            <path d="M76 318 L92 318 L90 330 L78 330 Z" fill={FILL} />
          </g>

          {/* ===== LEG RIGHT ===== */}
          <g
            id="leg-R"
            style={{
              transform: `rotate(${legSwing(frame)}deg)`,
              transformOrigin: "116px 210px",
            }}
          >
            <path d="M116 210 L122 320" stroke={FILL} strokeWidth="16" strokeLinecap="round" fill="none" />
            <path d="M112 318 L128 318 L126 330 L114 330 Z" fill={FILL} />
          </g>

          {/* ===== BOOK (visual anchor: kind="book") ===== */}
          <g id="book-anchor">
            <rect x="86" y="160" width="28" height="36" rx="2" fill="url(#rb-book-glow)" stroke="#8f8a7c" strokeWidth="1" />
            <line x1="100" y1="162" x2="100" y2="194" stroke="#8f8a7c" strokeWidth="1.5" />
            <line x1="90" y1="170" x2="96" y2="170" stroke="#8f8a7c" strokeWidth="1" />
            <line x1="104" y1="182" x2="110" y2="182" stroke="#8f8a7c" strokeWidth="1" />
          </g>
        </g>
      </g>
    </svg>
  );
};

/**
 * Rig animation curves — limited-motion, puppet-like:
 * slow, deliberate, stiff. No bounce.
 */
const headTilt = (frame: number) => Math.sin((frame / 150) * Math.PI * 2) * 8;
const armSway = (frame: number) => Math.sin((frame / 180) * Math.PI * 2) * 4;
const legSwing = (frame: number) => Math.sin((frame / 60) * Math.PI * 2) * 10;
