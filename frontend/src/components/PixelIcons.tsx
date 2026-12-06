import React from "react";

export const NexusHexLogo: React.FC<{ size?: number }> = ({ size = 34 }) => (
  <svg width={size} height={size} viewBox="0 0 36 36" shapeRendering="crispEdges">
    <polygon points="18,2 32,10 32,26 18,34 4,26 4,10" fill="#08160f" stroke="#00FF66" strokeWidth="2" />
    <path d="M12 24V12H15L21 20V12H24V24H21L15 16V24H12Z" fill="#00FF66" />
  </svg>
);

export const PixelNavIcon: React.FC<{ id: string; active?: boolean }> = ({ id, active }) => {
  const c = active ? "#00FF66" : "#84a090";
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" shapeRendering="crispEdges">
      {id === "home" && (
        <>
          <rect x="7" y="2" width="2" height="2" fill={c} />
          <rect x="4" y="4" width="8" height="2" fill={c} />
          <rect x="2" y="6" width="12" height="2" fill={c} />
          <rect x="3" y="8" width="10" height="6" fill={c} opacity="0.7" />
          <rect x="6" y="10" width="4" height="4" fill="#050807" />
        </>
      )}
      {id === "room" && (
        <>
          <rect x="2" y="3" width="12" height="8" fill={c} opacity="0.25" />
          <rect x="2" y="3" width="12" height="2" fill={c} />
          <rect x="2" y="9" width="12" height="2" fill={c} />
          <rect x="6" y="11" width="4" height="2" fill={c} />
          <rect x="4" y="13" width="8" height="1" fill={c} />
        </>
      )}
      {id === "studio" && (
        <>
          <rect x="2" y="3" width="12" height="2" fill={c} />
          <rect x="4" y="3" width="3" height="2" fill="#b8ffd5" />
          <rect x="2" y="7" width="12" height="2" fill={c} />
          <rect x="9" y="7" width="3" height="2" fill="#b8ffd5" />
          <rect x="2" y="11" width="12" height="2" fill={c} />
          <rect x="6" y="11" width="3" height="2" fill="#b8ffd5" />
        </>
      )}
      {id === "worlds" && (
        <>
          <rect x="5" y="2" width="6" height="2" fill={c} />
          <rect x="3" y="4" width="10" height="8" fill={c} opacity="0.3" />
          <rect x="3" y="4" width="2" height="8" fill={c} />
          <rect x="11" y="4" width="2" height="8" fill={c} />
          <rect x="5" y="12" width="6" height="2" fill={c} />
          <rect x="6" y="6" width="4" height="4" fill={c} />
        </>
      )}
      {id === "library" && (
        <>
          <rect x="2" y="2" width="5" height="5" fill={c} />
          <rect x="9" y="2" width="5" height="5" fill={c} opacity="0.7" />
          <rect x="2" y="9" width="5" height="5" fill={c} opacity="0.7" />
          <rect x="9" y="9" width="5" height="5" fill={c} />
        </>
      )}
      {id === "control" && (
        <>
          <rect x="5" y="2" width="6" height="12" fill={c} opacity="0.3" />
          <rect x="5" y="2" width="6" height="2" fill={c} />
          <rect x="7" y="4" width="2" height="4" fill={c} />
          <rect x="4" y="4" width="1" height="8" fill={c} />
          <rect x="11" y="4" width="1" height="8" fill={c} />
          <rect x="5" y="12" width="6" height="2" fill={c} />
        </>
      )}
      {id === "sync" && (
        <>
          <rect x="3" y="4" width="10" height="2" fill={c} />
          <rect x="11" y="2" width="2" height="2" fill={c} />
          <rect x="3" y="10" width="10" height="2" fill={c} />
          <rect x="3" y="12" width="2" height="2" fill={c} />
        </>
      )}
      {id === "performance" && (
        <>
          <rect x="2" y="9" width="3" height="5" fill={c} />
          <rect x="6" y="5" width="3" height="9" fill={c} />
          <rect x="10" y="2" width="3" height="12" fill={c} />
        </>
      )}
      {id === "lab" && (
        <>
          <rect x="5" y="2" width="6" height="2" fill={c} />
          <rect x="6" y="4" width="4" height="4" fill={c} opacity="0.4" />
          <rect x="4" y="8" width="8" height="6" fill={c} />
        </>
      )}
      {id === "bridge" && (
        <>
          <rect x="4" y="3" width="8" height="10" fill={c} opacity="0.35" />
          <rect x="2" y="5" width="2" height="2" fill={c} />
          <rect x="2" y="9" width="2" height="2" fill={c} />
          <rect x="12" y="5" width="2" height="2" fill={c} />
          <rect x="12" y="9" width="2" height="2" fill={c} />
          <rect x="6" y="6" width="4" height="4" fill={c} />
        </>
      )}
    </svg>
  );
};

export const NyxMascotWidget: React.FC<{ gpuTemp?: number | null; collapsed?: boolean }> = ({
  gpuTemp,
  collapsed,
}) => (
  <div
    style={{
      display: "flex",
      alignItems: "center",
      gap: 10,
      padding: collapsed ? "8px 4px" : "8px 10px",
      background: "#08100c",
      border: "1px solid var(--border)",
      borderRadius: 4,
      marginTop: 8,
    }}
  >
    <img src="/assets/nyx-mascot.png" alt="Nyx" className="nyx-img pixel-img" style={{ width: collapsed ? 40 : 52, height: collapsed ? 40 : 52 }} />
    {!collapsed && (
      <div style={{ minWidth: 0 }}>
        <div style={{ fontFamily: "Consolas", fontWeight: 800, color: "var(--primary)", fontSize: 12 }}>
          Nyx <span className="muted" style={{ fontWeight: 400 }}>· Guardiã</span>
        </div>
        <div className="muted" style={{ fontSize: 11, fontFamily: "Consolas" }}>
          GPU {gpuTemp != null ? `${Math.round(gpuTemp)}°C` : "--"} · 5V OK
        </div>
      </div>
    )}
  </div>
);

export const deviceSpritePath = (category: string, name: string): string => {
  const n = (category + " " + name).toLowerCase();
  if (n.includes("mouse") || n.includes("kaus")) return "/assets/hardware/mouse.png";
  if (n.includes("teclado") || n.includes("keyboard") || n.includes("semico")) return "/assets/hardware/keyboard.png";
  if (n.includes("ram") || n.includes("fury") || n.includes("dram")) return "/assets/hardware/ram.png";
  if (n.includes("gpu") || n.includes("rtx") || n.includes("geforce")) return "/assets/hardware/gpu.png";
  if (n.includes("bridge") || n.includes("esp32")) return "/assets/hardware/esp32.png";
  return "/assets/hardware/mobo.png";
};

export const PixelRoomInteractive: React.FC<{
  colorHex: string;
  ambientHex?: string;
  effectId?: string;
  onSelectPage: (page: "control" | "studio" | "sync" | "performance" | "bridge") => void;
}> = ({ colorHex, ambientHex, effectId = "static", onSelectPage }) => {
  const animClass =
    effectId === "rainbow" || effectId === "color_cycle" || effectId === "dl_arconte"
      ? "anim-rainbow"
      : effectId !== "static"
        ? "anim-pulse"
        : "";
  const roomTint = ambientHex || colorHex;

  return (
    <div className="pixel-room-wrap">
      <img src="/assets/pixel-room.webp" alt="NEXUS Pixel Room" className="pixel-room-img" />
      {/* World ambiance over window & room atmosphere */}
      <div
        className="pixel-room-aura"
        style={{ background: `radial-gradient(circle at 50% 34%, ${roomTint}, transparent 74%)` }}
      />
      {/* Individual component lighting masks over original art */}
      <div
        className={`zone-mask ${animClass}`}
        style={{
          left: "37%", top: "38%", width: "25%", height: "25%",
          background: `radial-gradient(circle, ${colorHex} 0%, transparent 75%)`,
        }}
      />
      <div
        className={`zone-mask ${animClass}`}
        style={{
          left: "38%", top: "68%", width: "23%", height: "9%",
          background: `linear-gradient(90deg, ${colorHex}, ${roomTint})`,
        }}
      />
      <div
        className={`zone-mask ${animClass}`}
        style={{
          left: "61%", top: "69%", width: "8%", height: "8%",
          background: `radial-gradient(circle, ${colorHex} 0%, transparent 75%)`,
        }}
      />
      <div
        className={`zone-mask ${animClass}`}
        style={{
          left: "24%", top: "59%", width: "10%", height: "16%",
          background: `radial-gradient(circle, ${roomTint} 0%, transparent 75%)`,
        }}
      />
      <div
        className={`zone-mask ${animClass}`}
        style={{
          left: "73%", top: "40%", width: "20%", height: "31%",
          background: `radial-gradient(circle, ${colorHex} 0%, ${roomTint} 55%, transparent 80%)`,
        }}
      />
      <div className="scanlines" />

      <button className="hotspot" style={{ left: "50%", top: "51%" }} onClick={() => onSelectPage("studio")} title="Abrir Lighting Studio">
        <span className="hotspot-dot" /> Monitor · Studio
      </button>
      <button className="hotspot" style={{ left: "49%", top: "74%" }} onClick={() => onSelectPage("sync")} title="Teclado Semico (Somente leitura)">
        <span className="hotspot-dot" /> Teclado
      </button>
      <button className="hotspot" style={{ left: "65%", top: "74%" }} onClick={() => onSelectPage("control")} title="Configurar ELG KAUS Wireless">
        <span className="hotspot-dot" /> ELG KAUS
      </button>
      <button className="hotspot" style={{ left: "83%", top: "48%" }} onClick={() => onSelectPage("sync")} title="ASUS TUF + Kingston Fury">
        <span className="hotspot-dot" /> PC · Aura & RAM
      </button>
      <button className="hotspot" style={{ left: "83%", top: "61%" }} onClick={() => onSelectPage("performance")} title="Telemetria RTX 3050">
        <span className="hotspot-dot" /> RTX 3050
      </button>
      <button className="hotspot" style={{ left: "29%", top: "68%" }} onClick={() => onSelectPage("bridge")} title="NEXUS Bridge 5V ARGB">
        <span className="hotspot-dot" /> Headset · Bridge
      </button>
    </div>
  );
};
