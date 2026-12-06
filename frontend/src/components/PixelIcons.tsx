import React from "react";

export const NexusHexLogo: React.FC<{ size?: number }> = ({ size = 28 }) => (
  <svg width={size} height={size} viewBox="0 0 32 32" fill="none">
    <polygon points="16,2 28,9 28,23 16,30 4,23 4,9" fill="#101613" stroke="#00FF66" strokeWidth="2" />
    <path d="M11 21V11L21 21V11" stroke="#B8FFD5" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const PixelCatMascot: React.FC<{ accent?: string }> = ({ accent = "#00FF66" }) => (
  <svg width="56" height="52" viewBox="0 0 24 22" shapeRendering="crispEdges">
    <rect x="4" y="2" width="3" height="3" fill="#0B110E" stroke="#24362C" strokeWidth="0.5" />
    <rect x="14" y="2" width="3" height="3" fill="#0B110E" stroke="#24362C" strokeWidth="0.5" />
    <rect x="4" y="5" width="13" height="8" fill="#141C18" stroke="#24362C" strokeWidth="0.5" />
    <rect x="6" y="8" width="2" height="2" fill={accent} />
    <rect x="12" y="8" width="2" height="2" fill={accent} />
    <rect x="5" y="13" width="11" height="7" fill="#101613" stroke="#24362C" strokeWidth="0.5" />
    <rect x="16" y="15" width="4" height="2" fill="#141C18" />
    <rect x="18" y="13" width="2" height="2" fill="#141C18" />
    <rect x="2" y="20" width="18" height="2" fill={accent} opacity="0.45" />
  </svg>
);

export const PixelRoomSvg: React.FC<{
  glow: string;
  onSelectDevice?: (hint: string) => void;
}> = ({ glow, onSelectDevice }) => (
  <svg viewBox="0 0 560 230" width="100%" height="100%" style={{ display: "block", background: "#090E0C", borderRadius: 6 }}>
    {/* Window + Cyberpunk Skyline */}
    <rect x="70" y="14" width="210" height="118" fill="#0D1722" stroke="#24362C" strokeWidth="2" />
    <rect x="86" y="76" width="22" height="56" fill="#132130" />
    <rect x="114" y="52" width="28" height="80" fill="#162738" />
    <rect x="148" y="64" width="24" height="68" fill="#132130" />
    <rect x="180" y="42" width="32" height="90" fill="#162738" />
    <rect x="220" y="70" width="26" height="62" fill="#132130" />
    <rect x="120" y="62" width="4" height="4" fill="#E6B450" />
    <rect x="188" y="54" width="4" height="4" fill={glow} />

    {/* Desk */}
    <polygon points="24,185 110,132 536,132 480,218 24,218" fill="#151E19" stroke="#283B30" strokeWidth="2" />

    {/* Monitor */}
    <g onClick={() => onSelectDevice?.("motherboard")} style={{ cursor: "pointer" }}>
      <rect x="126" y="52" width="142" height="84" rx="3" fill="#080C0A" stroke={glow} strokeWidth="2" />
      <rect x="132" y="58" width="130" height="72" fill="#0B1811" />
      <path d="M188 106V82L206 106V82" stroke={glow} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
      <rect x="190" y="136" width="14" height="16" fill="#24362C" />
    </g>

    {/* Keyboard (Semico) */}
    <g onClick={() => onSelectDevice?.("keyboard")} style={{ cursor: "pointer" }}>
      <rect x="122" y="162" width="120" height="24" rx="2" fill="#0C120F" stroke={glow} strokeWidth="1.5" />
      {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => (
        <rect key={i} x={128 + i * 11} y="167" width="8" height="5" fill={glow} opacity="0.8" />
      ))}
      <rect x="148" y="176" width="68" height="5" fill={glow} opacity="0.55" />
    </g>

    {/* Mouse (ELG KAUS) */}
    <g onClick={() => onSelectDevice?.("mouse")} style={{ cursor: "pointer" }}>
      <rect x="256" y="164" width="22" height="20" rx="8" fill="#0C120F" stroke={glow} strokeWidth="2" />
      <rect x="265" y="168" width="4" height="6" rx="1" fill={glow} />
    </g>

    {/* PC Tower + Spinning RGB Fans + RAM + GPU */}
    <g onClick={() => onSelectDevice?.("ram")} style={{ cursor: "pointer" }}>
      <rect x="356" y="34" width="136" height="148" rx="4" fill="#0D1411" stroke="#2D4236" strokeWidth="2" />
      <rect x="366" y="44" width="116" height="128" fill="#080C0A" stroke="#1E2D24" strokeWidth="1" />
      {/* 2 Spinning Fans */}
      {[78, 134].map((cy) => (
        <g key={cy} className="spin-fan">
          <circle cx="398" cy={cy} r="20" fill="none" stroke={glow} strokeWidth="2.5" />
          <line x1="398" y1={cy - 16} x2="398" y2={cy + 16} stroke={glow} strokeWidth="2" opacity="0.7" />
          <line x1="382" y1={cy} x2="414" y2={cy} stroke={glow} strokeWidth="2" opacity="0.7" />
        </g>
      ))}
      {/* Kingston Fury RAM Sticks */}
      <rect x="444" y="54" width="7" height="44" fill={glow} rx="1" />
      <rect x="456" y="54" width="7" height="44" fill={glow} rx="1" />
      {/* RTX 3050 GPU Shroud */}
      <rect x="424" y="114" width="48" height="16" rx="2" fill="#17201B" stroke="#394D42" strokeWidth="1.5" />
      <rect x="430" y="117" width="22" height="3" fill={glow} opacity="0.85" />
    </g>
  </svg>
);
