import React, { useEffect, useMemo, useState } from "react";
import {
  NexusHexLogo,
  NyxMascotWidget,
  PixelNavIcon,
  PixelRoomInteractive,
  deviceSpritePath,
} from "./components/PixelIcons";
import type { BridgeSnapshot, DeviceInfo, EffectDef, NexusWorld, SystemMetrics } from "./types";

type PageId =
  | "home"
  | "room"
  | "studio"
  | "worlds"
  | "library"
  | "control"
  | "sync"
  | "performance"
  | "lab"
  | "bridge";

const NAV_ITEMS: { id: PageId; label: string }[] = [
  { id: "home", label: "Command Center" },
  { id: "room", label: "Pixel Room" },
  { id: "studio", label: "Lighting Studio" },
  { id: "worlds", label: "NEXUS Worlds" },
  { id: "library", label: "Biblioteca" },
  { id: "control", label: "Control Center" },
  { id: "sync", label: "NEXUS Sync" },
  { id: "performance", label: "Performance" },
  { id: "lab", label: "Device Lab 2.0" },
  { id: "bridge", label: "NEXUS Bridge" },
];

const CircularGauge: React.FC<{ label: string; pct: number; center: string }> = ({ label, pct, center }) => {
  const r = 27;
  const c = 2 * Math.PI * r;
  const dash = c - (Math.max(0, Math.min(100, pct)) / 100) * c;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
      <svg width="72" height="72" viewBox="0 0 72 72">
        <circle cx="36" cy="36" r={r} fill="none" stroke="#16241c" strokeWidth="6" />
        <circle
          cx="36"
          cy="36"
          r={r}
          fill="none"
          stroke="var(--primary)"
          strokeWidth="6"
          strokeDasharray={c}
          strokeDashoffset={dash}
          transform="rotate(-90 36 36)"
          style={{ filter: "drop-shadow(0 0 4px rgba(0,255,102,0.55))" }}
        />
        <text x="36" y="40" textAnchor="middle" fill="#eef7f2" fontSize="12" fontFamily="Consolas" fontWeight="800">
          {center}
        </text>
      </svg>
      <span className="muted" style={{ fontFamily: "Consolas", fontWeight: 700, fontSize: 11 }}>
        {label}
      </span>
    </div>
  );
};

const Sparkline: React.FC<{ values: number[]; color?: string }> = ({ values, color = "#00ff66" }) => {
  const pts = (values.length ? values : [12, 18, 15, 22, 19, 24]).map((v, i, arr) => {
    const x = (i / Math.max(1, arr.length - 1)) * 220;
    const y = 26 - Math.max(0, Math.min(100, v)) * 0.24;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });
  return (
    <svg width="100%" height="28" viewBox="0 0 220 28" preserveAspectRatio="none">
      <polyline fill="none" stroke={color} strokeWidth="2" points={pts.join(" ")} />
    </svg>
  );
};

export default function App() {
  const [page, setPage] = useState<PageId>("home");
  const [collapsed, setCollapsed] = useState(false);
  const [search, setSearch] = useState("");
  const [devices, setDevices] = useState<DeviceInfo[]>([]);
  const [worlds, setWorlds] = useState<NexusWorld[]>([]);
  const [effects, setEffects] = useState<EffectDef[]>([]);
  const [bridge, setBridge] = useState<BridgeSnapshot | null>(null);
  const [openrgbOk, setOpenrgbOk] = useState(false);
  const [signalrgbStatus, setSignalrgbStatus] = useState("Desconhecido");
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null);
  const [cpuHistory, setCpuHistory] = useState<number[]>([8, 12, 10, 14, 9, 11]);

  const [globalHex, setGlobalHex] = useState("#00FF66");
  const [brightness, setBrightness] = useState(100);
  const [activeWorldId, setActiveWorldId] = useState("dl_deus_das_historias");
  const [activeEffectId, setActiveEffectId] = useState("dl_deus_das_historias");
  const [activeCollection, setActiveCollection] = useState("DARKLIGHT");
  const [activeEffectCategory, setActiveEffectCategory] = useState("Todos");
  const [toast, setToast] = useState("");
  const [guideOpen, setGuideOpen] = useState(false);

  const [dpiStages, setDpiStages] = useState<number[]>([400, 800, 1600, 2400, 3200, 4800, 6400]);
  const [dpiActive, setDpiActive] = useState<number>(2);
  const [kausMode, setKausMode] = useState<number>(1);
  const [studioTime, setStudioTime] = useState<number>(2.5);
  const [studioLayers, setStudioLayers] = useState([
    { id: 1, name: "Base Temporal", effect: "dl_deus_das_historias", blend: "normal", opacity: 100, enabled: true },
    { id: 2, name: "Onda Esmeralda", effect: "wave", blend: "add", opacity: 60, enabled: true },
  ]);

  const loadState = async () => {
    try {
      const r = await fetch("/api/state");
      const data = await r.json();
      setDevices(data.devices || []);
      setWorlds(data.worlds || []);
      setEffects(data.effects || []);
      setBridge(data.bridge || null);
      setOpenrgbOk(Boolean(data.openrgb_reachable));
      setSignalrgbStatus(data.signalrgb_status || "Desconhecido");
    } catch {
      /* backend starting */
    }
  };

  useEffect(() => {
    loadState();
    const t = setInterval(async () => {
      try {
        const r = await fetch("/api/metrics");
        const m: SystemMetrics = await r.json();
        setMetrics(m);
        setCpuHistory((prev) => [...prev.slice(-19), m.cpu_percent]);
      } catch {
        /* ignore */
      }
    }, 1500);
    return () => clearInterval(t);
  }, []);

  const activeWorld = useMemo(
    () => worlds.find((w) => w.world_id === activeWorldId) || worlds[0],
    [worlds, activeWorldId]
  );

  const collections = useMemo(() => {
    const seen: string[] = [];
    worlds.forEach((w) => {
      if (!seen.includes(w.collection)) seen.push(w.collection);
    });
    return seen;
  }, [worlds]);

  const effectCategories = useMemo(() => {
    const seen = ["Todos"];
    effects.forEach((e) => {
      if (!seen.includes(e.category)) seen.push(e.category);
    });
    return seen;
  }, [effects]);

  const controllableCount = useMemo(() => devices.filter((d) => d.controllable).length, [devices]);
  const favoriteEffects = useMemo(() => effects.slice(0, 5), [effects]);

  const notify = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(""), 3600);
  };

  const applyGlobalColor = async (hex = globalHex) => {
    setGlobalHex(hex);
    const r = await fetch("/api/lighting/global", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hex, brightness }),
    });
    const out = await r.json();
    notify(`Cor ${hex} aplicada (${(out.results || []).length} dispositivos avaliados).`);
  };

  const turnOffAll = async () => {
    await fetch("/api/lighting/off", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
    notify("Iluminação desligada nos controladores compatíveis.");
  };

  const activateWorld = async (w: NexusWorld) => {
    setActiveWorldId(w.world_id);
    setActiveEffectId(w.effect_id);
    setGlobalHex(w.accent_hex);
    document.documentElement.style.setProperty("--primary", w.accent_hex);
    await fetch("/api/lighting/effect", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ effect_id: w.effect_id, brightness }),
    });
    notify(`Mundo "${w.name}" (${w.collection}) ativado.`);
  };

  const applyEffect = async (e: EffectDef) => {
    setActiveEffectId(e.effect_id);
    if (e.palette && e.palette.length > 0) {
      setGlobalHex(e.palette[0]);
    }
    await fetch("/api/lighting/effect", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ effect_id: e.effect_id, brightness }),
    });
    notify(`Efeito "${e.name}" aplicado.`);
  };

  const updatePolicy = async (deviceId: string, policy: string) => {
    await fetch("/api/sync/policy", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ device_id: deviceId, policy }),
    });
    setDevices((prev) => prev.map((d) => (d.device_id === deviceId ? { ...d, policy } : d)));
    notify(`Política de sincronização atualizada: ${policy}.`);
  };

  const sendKausMode = async (modeId: number) => {
    setKausMode(modeId);
    const r = await fetch("/api/kaus/mode", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode_id: modeId }),
    });
    const out = await r.json();
    notify(out.ok ? `ELG KAUS: Modo ${modeId} enviado.` : out.message || "ELG KAUS offline.");
  };

  const sendKausDpi = async () => {
    const r = await fetch("/api/kaus/dpi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ stages: dpiStages, active_index: dpiActive }),
    });
    const out = await r.json();
    notify(out.ok ? `7 estágios de DPI salvos (ativo: ${dpiStages[dpiActive]}).` : out.message || "ELG KAUS offline.");
  };

  const sendBridgeColor = async (channelId: number) => {
    const r = await fetch("/api/bridge/color", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ channel_id: channelId, hex: globalHex, brightness, voltage: "5V_ARGB" }),
    });
    const out = await r.json();
    await loadState();
    notify(out.message || "Frame enviado ao NEXUS Bridge.");
  };

  const filteredEffects = useMemo(() => {
    const q = search.trim().toLowerCase();
    return effects.filter((e) => {
      const catOk = activeEffectCategory === "Todos" || e.category === activeEffectCategory;
      const qOk = !q || e.name.toLowerCase().includes(q) || e.category.toLowerCase().includes(q);
      return catOk && qOk;
    });
  }, [effects, search, activeEffectCategory]);

  const filteredDevices = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return devices;
    return devices.filter((d) => d.name.toLowerCase().includes(q) || d.category.toLowerCase().includes(q));
  }, [devices, search]);

  return (
    <div className="shell">
      <aside className={`sidebar ${collapsed ? "collapsed" : ""}`}>
        <div className="brand">
          <NexusHexLogo size={34} />
          {!collapsed && (
            <div style={{ flex: 1, minWidth: 0 }}>
              <div className="brand-title">NEXUS STUDIO 4.0</div>
              <div className="brand-sub">OVERDRIVE · PIXEL CORE</div>
            </div>
          )}
          <button
            className="btn"
            style={{ padding: "3px 7px", fontSize: 11 }}
            onClick={() => setCollapsed(!collapsed)}
            title="Recolher barra lateral"
          >
            {collapsed ? ">" : "<"}
          </button>
        </div>

        <nav className="nav">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              className={`nav-btn ${page === item.id ? "active" : ""}`}
              onClick={() => setPage(item.id)}
            >
              <PixelNavIcon id={item.id} active={page === item.id} />
              {!collapsed && <span>{item.label}</span>}
            </button>
          ))}
        </nav>

        <NyxMascotWidget gpuTemp={metrics?.gpu_temp_c} collapsed={collapsed} />
      </aside>

      <div className="main">
        <header className="topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span className="pill pill-ok">
              ● Conectado · {devices.length} dispositivos ({controllableCount} controláveis)
            </span>
            <span className="pill" style={{ cursor: "pointer" }} onClick={() => setPage("worlds")}>
              Mundo: {activeWorld?.name || "Deus das Histórias"}
            </span>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <input
              className="search-box"
              placeholder="Buscar efeitos, mundos ou hardware..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <button className="btn" onClick={() => setGuideOpen(true)}>
              Guia
            </button>
            <button className="btn btn-primary" onClick={() => applyGlobalColor(globalHex)}>
              Aplicar {globalHex}
            </button>
            <button className="btn" onClick={turnOffAll}>
              Desligar Tudo
            </button>
          </div>
        </header>

        <main className="content">
          {toast && (
            <div className="pill pill-ok" style={{ alignSelf: "flex-start" }}>
              ▸ {toast}
            </div>
          )}

          {page === "home" && (
            <>
              <div className="hero">
                {activeWorld && (
                  <img
                    src={`/assets/worlds/${activeWorld.world_id}.webp`}
                    alt={activeWorld.name}
                    className="hero-bg"
                  />
                )}
                <div className="hero-vignette" />
                <div className="scanlines" />
                <div className="hero-content">
                  <span className="hero-badge">MUNDO ATIVO · {activeWorld?.collection || "DARKLIGHT"}</span>
                  <div className="hero-title">{activeWorld?.name || "Deus das Histórias"}</div>
                  <div className="muted" style={{ color: "#c9e5d5" }}>
                    {activeWorld?.mood || "Energia arcana e linhas temporais esmeralda"}
                  </div>
                </div>
                <div className="hero-content" style={{ display: "flex", gap: 8 }}>
                  <button className="btn btn-primary" onClick={() => activeWorld && activateWorld(activeWorld)}>
                    Aplicar Mundo
                  </button>
                  <button className="btn" onClick={() => setPage("worlds")}>
                    Trocar Mundo
                  </button>
                </div>
              </div>

              <div className="bento bento-4">
                <div className="card">
                  <div className="card-title">
                    <PixelNavIcon id="control" active /> Dispositivos
                  </div>
                  <div className="kpi-val">{devices.length}</div>
                </div>
                <div className="card">
                  <div className="card-title">
                    <PixelNavIcon id="sync" active /> Controláveis
                  </div>
                  <div className="kpi-val" style={{ color: "var(--primary)" }}>
                    {controllableCount}
                  </div>
                </div>
                <div className="card">
                  <div className="card-title">
                    <PixelNavIcon id="bridge" active /> OpenRGB SDK
                  </div>
                  <div className="kpi-val" style={{ color: openrgbOk ? "var(--primary)" : "var(--warn)" }}>
                    {openrgbOk ? "Ativo (6742)" : "Standby"}
                  </div>
                </div>
                <div className="card">
                  <div className="card-title">
                    <PixelNavIcon id="worlds" active /> Cor Global (Prévia)
                  </div>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <input
                      type="color"
                      value={globalHex}
                      onChange={(e) => setGlobalHex(e.target.value.toUpperCase())}
                      style={{ width: 28, height: 22, border: "1px solid var(--border-bright)", background: "transparent", cursor: "pointer" }}
                    />
                    <span className="kpi-val" style={{ color: globalHex }}>
                      {globalHex}
                    </span>
                  </div>
                </div>
              </div>

              <div className="bento bento-2">
                <div className="card">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span className="card-title">
                      <PixelNavIcon id="room" active /> PIXEL ROOM — SETUP INTERATIVO
                    </span>
                    <span className="muted">Clique em um componente para configurar</span>
                  </div>
                  <PixelRoomInteractive
                    colorHex={globalHex}
                    ambientHex={activeWorld?.accent_hex}
                    effectId={activeEffectId}
                    onSelectPage={(p) => setPage(p)}
                  />
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  <div className="card">
                    <span className="card-title">
                      <PixelNavIcon id="performance" active /> MONITORAMENTO (TEMPO REAL)
                    </span>
                    <div style={{ display: "flex", justifyContent: "space-around", paddingTop: 2 }}>
                      <CircularGauge
                        label="CPU"
                        pct={metrics?.cpu_percent ?? 0}
                        center={`${Math.round(metrics?.cpu_percent ?? 0)}%`}
                      />
                      <CircularGauge
                        label="GPU"
                        pct={metrics?.gpu_temp_c ?? 40}
                        center={metrics?.gpu_temp_c != null ? `${Math.round(metrics.gpu_temp_c)}°C` : "--"}
                      />
                      <CircularGauge
                        label="RAM"
                        pct={metrics?.ram_percent ?? 0}
                        center={`${Math.round(metrics?.ram_percent ?? 0)}%`}
                      />
                    </div>
                    <Sparkline values={cpuHistory} color={globalHex} />
                  </div>

                  <div className="card" style={{ flex: 1 }}>
                    <span className="card-title">
                      <PixelNavIcon id="lab" active /> DISPOSITIVOS DETECTADOS
                    </span>
                    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                      {filteredDevices.map((d) => (
                        <div className="dev-row" key={d.device_id}>
                          <div style={{ display: "flex", alignItems: "center", gap: 9, minWidth: 0 }}>
                            <img
                              src={deviceSpritePath(d.category, d.name)}
                              alt={d.category}
                              className="pixel-img"
                              style={{ width: 28, height: 21, objectFit: "contain" }}
                            />
                            <span style={{ fontWeight: 600, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                              {d.name}
                            </span>
                          </div>
                          <span
                            className={`pill ${
                              d.controllable ? (d.backend === "openrgb" ? "pill-ok" : "pill-warn") : "pill-ro"
                            }`}
                          >
                            {d.controllable ? (d.backend === "openrgb" ? "Controlável" : "Parcial") : "Somente leitura"}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              <div className="card">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span className="card-title">
                    <PixelNavIcon id="library" active /> EFEITOS FAVORITOS ({effects.length} na biblioteca)
                  </span>
                  <button className="btn" style={{ padding: "3px 10px", fontSize: 11 }} onClick={() => setPage("library")}>
                    Ver todos
                  </button>
                </div>
                <div className="bento bento-5">
                  {favoriteEffects.map((e) => (
                    <div className="world-card" key={e.effect_id} style={{ cursor: "pointer" }} onClick={() => applyEffect(e)}>
                      <img src={`/assets/effects/${e.effect_id}.webp`} alt={e.name} className="effect-thumb" />
                      <div style={{ padding: "7px 9px", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <span style={{ fontWeight: 700, fontSize: 11.5 }}>{e.name}</span>
                        <span className="muted" style={{ fontSize: 10 }}>▶</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {page === "room" && (
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span className="card-title">
                  <PixelNavIcon id="room" active /> PIXEL ROOM 2.0 — CENÁRIO INTERATIVO EM PIXEL ART
                </span>
                <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                  <span className="muted">Cor Global:</span>
                  <input type="color" value={globalHex} onChange={(e) => setGlobalHex(e.target.value.toUpperCase())} />
                  <span className="muted">Brilho: {brightness}%</span>
                  <input type="range" min={10} max={100} value={brightness} onChange={(e) => setBrightness(Number(e.target.value))} />
                  <button className="btn btn-primary" onClick={() => applyGlobalColor(globalHex)}>
                    Sincronizar
                  </button>
                </div>
              </div>
              <PixelRoomInteractive colorHex={globalHex} onSelectPage={(p) => setPage(p)} />
            </div>
          )}

          {page === "worlds" && (
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                <span className="card-title">
                  <PixelNavIcon id="worlds" active /> NEXUS WORLDS — {collections.length} COLEÇÕES ({worlds.length} MUNDOS EXCLUSIVOS)
                </span>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {collections.map((c) => (
                    <button
                      key={c}
                      className={`btn ${activeCollection === c ? "btn-primary" : ""}`}
                      onClick={() => setActiveCollection(c)}
                    >
                      {c}
                    </button>
                  ))}
                </div>
              </div>
              <div className="bento bento-3">
                {worlds
                  .filter((w) => w.collection === activeCollection)
                  .map((w) => (
                    <div className="world-card" key={w.world_id} style={{ borderColor: w.world_id === activeWorldId ? w.accent_hex : undefined }}>
                      <img
                        src={`/assets/worlds/${w.world_id}.webp`}
                        alt={w.name}
                        loading="lazy"
                        className="world-banner"
                      />
                      <div style={{ padding: "10px 12px", display: "flex", flexDirection: "column", gap: 8, flex: 1 }}>
                        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                          <span style={{ fontFamily: "Consolas", fontWeight: 800, fontSize: 13 }}>{w.name}</span>
                          <span className="muted" style={{ fontFamily: "Consolas", fontSize: 10 }}>{w.accent_hex}</span>
                        </div>
                        <span className="muted">{w.mood}</span>
                        <div style={{ display: "flex", gap: 5 }}>
                          {w.palette.map((hex, i) => (
                            <span key={i} className="swatch" style={{ background: hex }} />
                          ))}
                        </div>
                        <button className="btn btn-primary" style={{ marginTop: "auto" }} onClick={() => activateWorld(w)}>
                          Ativar Mundo
                        </button>
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          )}

          {page === "library" && (
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                <span className="card-title">
                  <PixelNavIcon id="library" active /> BIBLIOTECA PROCEDURAL ({filteredEffects.length} / {effects.length} EFEITOS)
                </span>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {effectCategories.map((cat) => (
                    <button
                      key={cat}
                      className={`btn ${activeEffectCategory === cat ? "btn-primary" : ""}`}
                      onClick={() => setActiveEffectCategory(cat)}
                      style={{ padding: "4px 10px", fontSize: 11 }}
                    >
                      {cat}
                    </button>
                  ))}
                </div>
              </div>
              <div className="bento bento-4">
                {filteredEffects.map((e) => (
                  <div className="world-card" key={e.effect_id}>
                    <img
                      src={`/assets/effects/${e.effect_id}.webp`}
                      alt={e.name}
                      loading="lazy"
                      className="effect-thumb"
                    />
                    <div style={{ padding: "9px 11px", display: "flex", flexDirection: "column", gap: 6, flex: 1 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <span style={{ fontFamily: "Consolas", fontWeight: 800 }}>{e.name}</span>
                        <span className="pill" style={{ fontSize: 9.5, padding: "1px 6px" }}>{e.category}</span>
                      </div>
                      <span className="muted">{e.description}</span>
                      <div style={{ display: "flex", gap: 4 }}>
                        {e.palette.map((hex, i) => (
                          <span key={i} className="swatch" style={{ background: hex }} />
                        ))}
                      </div>
                      <button className="btn btn-primary" style={{ marginTop: "auto" }} onClick={() => applyEffect(e)}>
                        Aplicar Efeito
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {page === "control" && (
            <div className="card">
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <img src="/assets/hardware/mouse.png" alt="ELG KAUS" className="pixel-img" style={{ width: 48, height: 36 }} />
                <div>
                  <span className="card-title">CONTROL CENTER — ELG KAUS WIRELESS (MGKS)</span>
                  <div className="muted">
                    Modos 0..6, 7 estágios DPI (0C 63 10), Polling Rate e LOD | RGB personalizado não confirmado no firmware (MI_02&COL02 0xFF91).
                  </div>
                </div>
              </div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                {["0. Desligado", "1. Estático (Modo 1)", "2. Respiração", "3. Espectro", "4. Fluxo", "5. Corrida", "6. Neon"].map(
                  (lbl, i) => (
                    <button key={i} className={`btn ${kausMode === i ? "btn-primary" : ""}`} onClick={() => sendKausMode(i)}>
                      {lbl}
                    </button>
                  )
                )}
              </div>
              <span className="card-title" style={{ marginTop: 6 }}>
                7 ESTÁGIOS DE DPI (PROTOCOLO 0C 63 10)
              </span>
              <div className="bento bento-4">
                {dpiStages.map((val, idx) => (
                  <div key={idx} style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <input type="radio" checked={dpiActive === idx} onChange={() => setDpiActive(idx)} />
                    <input
                      className="search-box"
                      style={{ width: 92 }}
                      type="number"
                      min={200}
                      max={10000}
                      step={100}
                      value={val}
                      onChange={(e) =>
                        setDpiStages((prev) => prev.map((x, j) => (j === idx ? Number(e.target.value) : x)))
                      }
                    />
                  </div>
                ))}
              </div>
              <div>
                <button className="btn btn-primary" onClick={sendKausDpi}>
                  Aplicar 7 Estágios DPI
                </button>
              </div>
            </div>
          )}

          {page === "studio" && (
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span className="card-title">
                  <PixelNavIcon id="studio" active /> NEXUS LIGHTING STUDIO 4.0 — CAMADAS & TIMELINE
                </span>
                <div style={{ display: "flex", gap: 8 }}>
                  <button
                    className="btn"
                    onClick={() => setStudioLayers((prev) => (prev.length > 1 ? prev.slice(0, -1) : prev))}
                  >
                    Remover Camada
                  </button>
                  <button
                    className="btn btn-primary"
                    onClick={() =>
                      applyEffect({
                        effect_id: studioLayers[0].effect,
                        name: studioLayers[0].name,
                        category: "Studio",
                        description: "",
                        palette: [globalHex],
                        default_speed: 50,
                      })
                    }
                  >
                    Aplicar Cena
                  </button>
                </div>
              </div>
              {studioLayers.map((layer) => (
                <div className="dev-row" key={layer.id}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <input
                      type="checkbox"
                      checked={layer.enabled}
                      onChange={() =>
                        setStudioLayers((prev) =>
                          prev.map((l) => (l.id === layer.id ? { ...l, enabled: !l.enabled } : l))
                        )
                      }
                    />
                    <span style={{ fontWeight: 700 }}>{layer.name}</span>
                    <span className="pill">{layer.blend}</span>
                    <span className="muted">Opacidade: {layer.opacity}%</span>
                  </div>
                  <input
                    type="range"
                    min={0}
                    max={100}
                    value={layer.opacity}
                    onChange={(e) =>
                      setStudioLayers((prev) =>
                        prev.map((l) => (l.id === layer.id ? { ...l, opacity: Number(e.target.value) } : l))
                      )
                    }
                  />
                </div>
              ))}
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <span className="muted" style={{ fontFamily: "Consolas" }}>
                  Timeline ({studioTime.toFixed(1)}s / 10.0s):
                </span>
                <input
                  type="range"
                  min={0}
                  max={10}
                  step={0.1}
                  value={studioTime}
                  onChange={(e) => setStudioTime(Number(e.target.value))}
                  style={{ flex: 1 }}
                />
              </div>
            </div>
          )}

          {page === "sync" && (
            <div className="card">
              <span className="card-title">
                <PixelNavIcon id="sync" active /> NEXUS SYNC 4.0 — POLÍTICAS POR DISPOSITIVO
              </span>
              <span className="muted">
                Dispositivos parcialmente compatíveis ou somente leitura seguem sua política sem interromper a sincronização global.
              </span>
              {devices.map((d) => (
                <div className="dev-row" key={d.device_id}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <img
                      src={deviceSpritePath(d.category, d.name)}
                      alt={d.category}
                      className="pixel-img"
                      style={{ width: 32, height: 24, objectFit: "contain" }}
                    />
                    <div>
                      <div style={{ fontWeight: 700 }}>{d.name}</div>
                      <div className="muted">
                        {d.backend} · {d.connection}
                      </div>
                    </div>
                  </div>
                  <select
                    className="search-box"
                    style={{ width: 230 }}
                    value={d.policy}
                    onChange={(e) => updatePolicy(d.device_id, e.target.value)}
                  >
                    <option value="sync_full">Sincronizar completamente</option>
                    <option value="native_equivalent">Usar equivalente nativo</option>
                    <option value="keep_current">Manter configuração atual</option>
                    <option value="exclude">Excluir da sincronização</option>
                    <option value="turn_off">Desligar durante sincronização</option>
                  </select>
                </div>
              ))}
            </div>
          )}

          {page === "performance" && (
            <div className="card">
              <span className="card-title">
                <PixelNavIcon id="performance" active /> NEXUS PERFORMANCE — TELEMETRIA REAL DE HARDWARE
              </span>
              <div className="bento bento-3">
                <div className="card">
                  <span className="card-title">CPU</span>
                  <div className="kpi-val">{metrics ? `${metrics.cpu_percent.toFixed(1)}%` : "--"}</div>
                  <Sparkline values={cpuHistory} color="#00ff66" />
                </div>
                <div className="card">
                  <span className="card-title">RAM</span>
                  <div className="kpi-val">{metrics ? `${metrics.ram_used_gb.toFixed(1)} / ${metrics.ram_total_gb.toFixed(1)} GB` : "--"}</div>
                  <span className="muted">{metrics ? `${metrics.ram_percent.toFixed(0)}% em uso` : ""}</span>
                </div>
                <div className="card">
                  <span className="card-title">NVIDIA RTX 3050</span>
                  <div className="kpi-val">{metrics?.gpu_temp_c != null ? `${Math.round(metrics.gpu_temp_c)}°C` : "--"}</div>
                  <span className="muted">Uso GPU: {metrics?.gpu_util_percent != null ? `${metrics.gpu_util_percent}%` : "--"}</span>
                </div>
              </div>
            </div>
          )}

          {page === "lab" && (
            <div className="card">
              <span className="card-title">
                <PixelNavIcon id="lab" active /> DEVICE LAB 2.0 — MATRIZ TÉCNICA DE COMPATIBILIDADE
              </span>
              <span className="muted">
                OpenRGB SDK: {openrgbOk ? "Conectado (127.0.0.1:6742)" : "Indisponível"} · SignalRGB Service: {signalrgbStatus}
              </span>
              {devices.map((d) => (
                <div className="dev-row" key={d.device_id}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <img
                      src={deviceSpritePath(d.category, d.name)}
                      alt={d.category}
                      className="pixel-img"
                      style={{ width: 32, height: 24, objectFit: "contain" }}
                    />
                    <div>
                      <div style={{ fontWeight: 700 }}>{d.name}</div>
                      <div className="muted">{d.notes || d.connection}</div>
                    </div>
                  </div>
                  <span className="pill">{d.capabilities.custom_rgb}</span>
                </div>
              ))}
            </div>
          )}

          {page === "bridge" && (
            <div className="card">
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <img src="/assets/hardware/esp32.png" alt="ESP32 Bridge" className="pixel-img" style={{ width: 44, height: 33 }} />
                <div>
                  <span className="card-title">NEXUS BRIDGE — SIMULADOR ESP32 (5V ARGB)</span>
                  <div className="muted">
                    Porta: {bridge?.port || "SIM-COM3"} · Protocolo: BRG3 v{bridge?.protocol || "3.0"} · Último frame:{" "}
                    {bridge?.last_frame || "Nenhum"}
                  </div>
                </div>
              </div>
              {(bridge?.channels || []).map((ch) => (
                <div className="dev-row" key={ch.channel_id}>
                  <div>
                    <div style={{ fontWeight: 700 }}>{ch.name}</div>
                    <div className="muted">
                      {ch.led_count} LEDs · {ch.voltage} · {ch.estimated_ma} / {ch.max_ma} mA
                    </div>
                  </div>
                  <button className="btn btn-primary" onClick={() => sendBridgeColor(ch.channel_id)}>
                    Enviar {globalHex}
                  </button>
                </div>
              ))}
            </div>
          )}
        </main>
      </div>

      {guideOpen && (
        <div className="modal-backdrop" onClick={() => setGuideOpen(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 style={{ marginTop: 0, color: "var(--primary)", fontFamily: "Consolas" }}>
              NEXUS STUDIO 4.0 — PROJECT OVERDRIVE
            </h3>
            <p className="muted">Your hardware. Your rules.</p>
            <ul style={{ lineHeight: 1.7 }}>
              <li>
                <b>Pixel Room:</b> Clique nos componentes do cenário em pixel art para abrir o controle correspondente.
              </li>
              <li>
                <b>NEXUS Worlds:</b> 6 coleções temáticas e 37 mundos com banners cinematográficos exclusivos.
              </li>
              <li>
                <b>ELG KAUS:</b> Modos nativos 0..6 e 7 estágios de DPI com protocolo validado no hardware real.
              </li>
              <li>
                <b>NEXUS Sync 4.0:</b> Políticas independentes por dispositivo sem interrupção global.
              </li>
              <li>
                <b>NEXUS Bridge:</b> Simulador ESP32 5V ARGB (protocolo BRG3) com proteção contra 12V e sobrecarga.
              </li>
            </ul>
            <button className="btn btn-primary" onClick={() => setGuideOpen(false)}>
              Fechar Guia
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
