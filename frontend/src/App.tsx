import React, { useEffect, useMemo, useState } from "react";
import { NexusHexLogo, PixelCatMascot, PixelRoomSvg } from "./components/PixelIcons";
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

const NAV_ITEMS: { id: PageId; label: string; tag: string }[] = [
  { id: "home", label: "Command Center", tag: "CMD" },
  { id: "room", label: "Pixel Room", tag: "ROM" },
  { id: "studio", label: "Lighting Studio", tag: "STD" },
  { id: "worlds", label: "NEXUS Worlds", tag: "WLD" },
  { id: "library", label: "Biblioteca", tag: "LIB" },
  { id: "control", label: "Control Center", tag: "DEV" },
  { id: "sync", label: "NEXUS Sync", tag: "SYN" },
  { id: "performance", label: "Performance", tag: "MON" },
  { id: "lab", label: "Device Lab 2.0", tag: "LAB" },
  { id: "bridge", label: "NEXUS Bridge", tag: "ESP" },
];

const CircularGauge: React.FC<{ label: string; pct: number; center: string }> = ({ label, pct, center }) => {
  const r = 28;
  const c = 2 * Math.PI * r;
  const dash = c - (Math.max(0, Math.min(100, pct)) / 100) * c;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
      <svg width="74" height="74" viewBox="0 0 74 74">
        <circle cx="37" cy="37" r={r} fill="none" stroke="#1b2921" strokeWidth="6" />
        <circle
          cx="37"
          cy="37"
          r={r}
          fill="none"
          stroke="var(--primary)"
          strokeWidth="6"
          strokeDasharray={c}
          strokeDashoffset={dash}
          transform="rotate(-90 37 37)"
        />
        <text x="37" y="41" textAnchor="middle" fill="#eef6f1" fontSize="12" fontFamily="Consolas" fontWeight="700">
          {center}
        </text>
      </svg>
      <span className="muted" style={{ fontFamily: "Consolas", fontWeight: 700 }}>
        {label}
      </span>
    </div>
  );
};

export default function App() {
  const [page, setPage] = useState<PageId>("home");
  const [collapsed, setCollapsed] = useState(false);
  const [search, setSearch] = useState("");
  const [mascotEnabled, setMascotEnabled] = useState(true);
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const [devices, setDevices] = useState<DeviceInfo[]>([]);
  const [worlds, setWorlds] = useState<NexusWorld[]>([]);
  const [effects, setEffects] = useState<EffectDef[]>([]);
  const [bridge, setBridge] = useState<BridgeSnapshot | null>(null);
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null);
  const [openrgbOk, setOpenrgbOk] = useState(false);
  const [signalStatus, setSignalStatus] = useState("...");

  const [activeColor, setActiveColor] = useState("#00FF66");
  const [brightness, setBrightness] = useState(100);
  const [activeWorld, setActiveWorld] = useState<NexusWorld | null>(null);
  const [worldCol, setWorldCol] = useState("DARKLIGHT");
  const [effectCat, setEffectCat] = useState("Todos");
  const [kausDpi, setKausDpi] = useState([400, 800, 1600, 2400, 3200, 4800, 6400]);
  const [kausActiveDpi, setKausActiveDpi] = useState(2);

  // Lighting Studio 4.0 state with Undo/Redo
  const [studioLayers, setStudioLayers] = useState([
    { id: "l1", name: "Base Temporal", effect: "dl_deus_das_historias", blend: "normal", opacity: 100, enabled: true },
    { id: "l2", name: "Onda Esmeralda", effect: "wave", blend: "add", opacity: 60, enabled: true },
  ]);
  const [undoStack, setUndoStack] = useState<typeof studioLayers[]>([]);
  const [timelineSec, setTimelineSec] = useState(2.5);

  const notify = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 3500);
  };

  const fetchState = async () => {
    try {
      const r = await fetch("/api/state");
      if (!r.ok) return;
      const d = await r.json();
      setDevices(d.devices || []);
      setWorlds(d.worlds || []);
      setEffects(d.effects || []);
      setBridge(d.bridge || null);
      setOpenrgbOk(Boolean(d.openrgb_reachable));
      setSignalStatus(d.signalrgb_status || "N/A");
      if (!activeWorld && d.worlds?.length) setActiveWorld(d.worlds[0]);
    } catch {
      /* Preview mode without server */
    }
  };

  const fetchMetrics = async () => {
    try {
      const r = await fetch("/api/metrics");
      if (r.ok) setMetrics(await r.json());
    } catch {
      /* Ignore */
    }
  };

  useEffect(() => {
    fetchState();
    fetchMetrics();
    const id = setInterval(fetchMetrics, 2000);
    return () => clearInterval(id);
  }, []);

  const applyGlobal = async (hex: string) => {
    setActiveColor(hex);
    try {
      await fetch("/api/lighting/global", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ hex, brightness }),
      });
      notify(`Cor ${hex} aplicada conforme política de cada dispositivo.`);
    } catch {
      notify(`Prévia atualizada para ${hex}.`);
    }
  };

  const applyEffect = async (eff: { effect_id: string; name: string; palette: string[] }) => {
    setActiveColor(eff.palette[0] || "#00FF66");
    try {
      await fetch("/api/lighting/effect", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ effect_id: eff.effect_id, brightness }),
      });
      notify(`Efeito '${eff.name}' ativado nos dispositivos Direct Mode.`);
    } catch {
      notify(`Prévia do efeito '${eff.name}'.`);
    }
  };

  const turnOffAll = async () => {
    setActiveColor("#000000");
    try {
      await fetch("/api/lighting/off", { method: "POST" });
      notify("Iluminação desligada nos dispositivos compatíveis.");
    } catch {
      notify("Prévia: iluminação desligada.");
    }
  };

  const updatePolicy = async (device_id: string, policy: string) => {
    setDevices((prev) => prev.map((d) => (d.device_id === device_id ? { ...d, policy } : d)));
    await fetch("/api/sync/policy", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ device_id, policy }),
    });
    notify("Política de sincronização atualizada.");
  };

  const filteredEffects = useMemo(() => {
    return effects.filter(
      (e) =>
        (effectCat === "Todos" || e.category === effectCat) &&
        (!search || e.name.toLowerCase().includes(search.toLowerCase()))
    );
  }, [effects, effectCat, search]);

  const controllableCount = devices.filter((d) => d.controllable).length;

  return (
    <div className="shell" style={{ ["--primary" as string]: activeWorld?.accent_hex || "#00FF66" }}>
      <aside className={`sidebar ${collapsed ? "collapsed" : ""}`}>
        <div className="brand">
          <NexusHexLogo size={30} />
          {!collapsed && (
            <div style={{ flex: 1 }}>
              <div className="brand-title">NEXUS STUDIO 4.0</div>
              <div className="brand-sub">PROJECT OVERDRIVE</div>
            </div>
          )}
          <button className="btn" style={{ padding: "4px 8px" }} onClick={() => setCollapsed(!collapsed)}>
            {collapsed ? ">" : "<"}
          </button>
        </div>

        <nav className="nav">
          {NAV_ITEMS.map((n) => (
            <button
              key={n.id}
              className={`nav-btn ${page === n.id ? "active" : ""}`}
              onClick={() => setPage(n.id)}
              title={n.label}
            >
              <span className="pill" style={{ fontFamily: "Consolas", fontSize: 10 }}>
                {n.tag}
              </span>
              {!collapsed && <span>{n.label}</span>}
            </button>
          ))}
        </nav>

        {!collapsed && mascotEnabled && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
              padding: "10px 8px 4px",
              borderTop: "1px solid var(--border)",
            }}
          >
            <PixelCatMascot accent={activeWorld?.accent_hex || "#00FF66"} />
            <div>
              <div style={{ fontFamily: "Consolas", fontSize: 11, fontWeight: 700 }}>Nyx</div>
              <div className="muted" style={{ fontSize: 10 }}>
                {metrics?.gpu_temp_c ? `GPU ${metrics.gpu_temp_c}°C` : "Observando setup"}
              </div>
            </div>
          </div>
        )}
      </aside>

      <div className="main">
        <header className="topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span className="pill pill-ok">
              {devices.length} dispositivos ({controllableCount} controláveis)
            </span>
            <span className="pill">Mundo: {activeWorld?.name || "Deus das Histórias"}</span>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <input
              className="search-box"
              placeholder="Buscar efeitos, mundos ou dispositivos..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <button className="btn" onClick={() => setShowOnboarding(!showOnboarding)}>
              Guia
            </button>
            <button className="btn btn-primary" onClick={() => applyGlobal("#00FF66")}>
              Aplicar #00FF66
            </button>
            <button className="btn" onClick={turnOffAll}>
              Desligar Tudo
            </button>
          </div>
        </header>

        <main className="content">
          {showOnboarding && (
            <div className="card" style={{ borderColor: "var(--primary)" }}>
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <div className="card-title">Bem-vindo ao NEXUS STUDIO 4.0 — Your hardware. Your rules.</div>
                <button className="btn" onClick={() => setShowOnboarding(false)}>
                  Fechar
                </button>
              </div>
              <div className="muted">
                1. Clique em qualquer dispositivo na Pixel Room para configurar. 2. Use NEXUS Sync para definir políticas individuais
                (ex: manter efeito nativo no ELG KAUS sem interromper a sincronização). 3. Crie composições em camadas no Lighting Studio.
              </div>
            </div>
          )}

          {page === "home" && (
            <>
              <div
                className="hero"
                style={{ ["--hero-glow" as string]: `${activeWorld?.accent_hex || "#00FF66"}38` }}
              >
                <div>
                  <span className="hero-badge">MUNDO ATIVO • {activeWorld?.collection || "DARKLIGHT"}</span>
                  <div className="hero-title">{activeWorld?.name || "Deus das Histórias"}</div>
                  <div className="muted">{activeWorld?.mood || "Energia arcana e linhas temporais esmeralda"}</div>
                </div>
                <div style={{ display: "flex", gap: 8 }}>
                  <button
                    className="btn btn-primary"
                    onClick={() =>
                      activeWorld &&
                      applyEffect({ effect_id: activeWorld.effect_id, name: activeWorld.name, palette: activeWorld.palette })
                    }
                  >
                    Aplicar Mundo
                  </button>
                  <button className="btn" onClick={() => setPage("worlds")}>
                    Trocar Mundo
                  </button>
                </div>
              </div>

              <div className="bento bento-4">
                <div className="card">
                  <div className="muted">Dispositivos</div>
                  <div className="kpi-val">{devices.length}</div>
                </div>
                <div className="card">
                  <div className="muted">Controláveis</div>
                  <div className="kpi-val" style={{ color: "var(--primary)" }}>
                    {controllableCount}
                  </div>
                </div>
                <div className="card">
                  <div className="muted">OpenRGB SDK</div>
                  <div className="kpi-val">{openrgbOk ? "Ativo" : "Inativo"}</div>
                </div>
                <div className="card">
                  <div className="muted">Cor Global (Prévia)</div>
                  <div className="kpi-val" style={{ color: activeColor === "#000000" ? "var(--muted)" : activeColor }}>
                    {activeColor}
                  </div>
                </div>
              </div>

              <div className="bento bento-2">
                <div className="card">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div className="card-title">Pixel Room — Setup Interativo</div>
                    <span className="muted">Clique em um componente para abrir</span>
                  </div>
                  <div style={{ height: 235 }}>
                    <PixelRoomSvg
                      glow={activeColor === "#000000" ? "#24362c" : activeColor}
                      onSelectDevice={(hint) => {
                        setPage(hint === "mouse" ? "control" : "room");
                        notify(`Selecionado: ${hint.toUpperCase()}`);
                      }}
                    />
                  </div>
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  <div className="card">
                    <div className="card-title">Monitoramento Real</div>
                    <div style={{ display: "flex", justifyContent: "space-around", padding: "6px 0" }}>
                      <CircularGauge
                        label="CPU"
                        pct={metrics?.cpu_percent || 0}
                        center={`${Math.round(metrics?.cpu_percent || 0)}%`}
                      />
                      <CircularGauge
                        label="GPU"
                        pct={metrics?.gpu_util_percent || 0}
                        center={metrics?.gpu_temp_c !== null && metrics?.gpu_temp_c !== undefined ? `${metrics.gpu_temp_c}°C` : "N/D"}
                      />
                      <CircularGauge
                        label="RAM"
                        pct={metrics?.ram_percent || 0}
                        center={`${Math.round(metrics?.ram_percent || 0)}%`}
                      />
                    </div>
                  </div>

                  <div className="card" style={{ flex: 1 }}>
                    <div className="card-title">Dispositivos Detectados</div>
                    {devices.map((d) => (
                      <div key={d.device_id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <span style={{ fontSize: 12 }}>{d.name}</span>
                        <span className={`pill ${d.controllable ? "pill-ok" : "pill-warn"}`}>
                          {d.controllable ? (d.backend === "native_hid" ? "Parcial" : "Compatível") : "Somente leitura"}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="bento bento-5">
                {[
                  { id: "studio" as PageId, t: "Lighting Studio", s: "Camadas & Timeline" },
                  { id: "control" as PageId, t: "Control Center", s: "ELG KAUS & Periféricos" },
                  { id: "library" as PageId, t: "Biblioteca", s: `${effects.length} efeitos procedurais` },
                  { id: "sync" as PageId, t: "NEXUS Sync 4.0", s: "Políticas por dispositivo" },
                  { id: "bridge" as PageId, t: "NEXUS Bridge", s: "Simulador ESP32 5V" },
                ].map((a) => (
                  <button
                    key={a.id}
                    className="card"
                    style={{ cursor: "pointer", textAlign: "left" }}
                    onClick={() => setPage(a.id)}
                  >
                    <div className="card-title">{a.t}</div>
                    <div className="muted">{a.s}</div>
                  </button>
                ))}
              </div>
            </>
          )}

          {page === "room" && (
            <div className="card">
              <div className="card-title">Pixel Room 2.0 — Cenário Interativo</div>
              <div style={{ height: 340 }}>
                <PixelRoomSvg glow={activeColor} onSelectDevice={() => setPage("control")} />
              </div>
              <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
                <label className="muted">Cor de Prévia / Sincronização:</label>
                <input type="color" value={activeColor} onChange={(e) => applyGlobal(e.target.value.toUpperCase())} />
                <label className="muted">Brilho: {brightness}%</label>
                <input type="range" min={0} max={100} value={brightness} onChange={(e) => setBrightness(Number(e.target.value))} />
              </div>
            </div>
          )}

          {page === "worlds" && (
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div className="card-title">NEXUS Worlds — 6 Coleções Temáticas</div>
                <div style={{ display: "flex", gap: 6 }}>
                  {["DARKLIGHT", "Cyberpunk", "Cósmica", "Natural", "Minimalista", "Retro Pixel"].map((col) => (
                    <button
                      key={col}
                      className={`btn ${worldCol === col ? "btn-primary" : ""}`}
                      onClick={() => setWorldCol(col)}
                    >
                      {col}
                    </button>
                  ))}
                </div>
              </div>
              <div className="bento bento-3">
                {worlds
                  .filter((w) => w.collection === worldCol)
                  .map((w) => (
                    <div key={w.world_id} className="card" style={{ borderLeft: `4px solid ${w.accent_hex}` }}>
                      <div className="card-title">{w.name}</div>
                      <div className="muted">{w.mood}</div>
                      <div style={{ display: "flex", gap: 4 }}>
                        {w.palette.map((hx) => (
                          <span key={hx} style={{ width: 18, height: 10, background: hx, borderRadius: 2 }} />
                        ))}
                      </div>
                      <button
                        className="btn btn-primary"
                        onClick={() => {
                          setActiveWorld(w);
                          applyEffect({ effect_id: w.effect_id, name: w.name, palette: w.palette });
                        }}
                      >
                        Ativar Mundo
                      </button>
                    </div>
                  ))}
              </div>
            </div>
          )}

          {page === "library" && (
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div className="card-title">Biblioteca Procedural 4.0 ({filteredEffects.length} efeitos)</div>
                <select className="search-box" style={{ width: 180 }} value={effectCat} onChange={(e) => setEffectCat(e.target.value)}>
                  {["Todos", "DARKLIGHT", "Clássicos", "Natureza", "Cosmos", "Tecnologia", "Cinematográficos", "Minimalistas"].map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div className="bento bento-3">
                {filteredEffects.slice(0, 24).map((e) => (
                  <div key={e.effect_id} className="card">
                    <div
                      style={{
                        height: 8,
                        borderRadius: 4,
                        background: `linear-gradient(90deg, ${e.palette.join(", ")})`,
                      }}
                    />
                    <div className="card-title">{e.name}</div>
                    <div className="muted">{e.description}</div>
                    <button className="btn btn-primary" onClick={() => applyEffect(e)}>
                      Aplicar Efeito
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {page === "studio" && (
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div className="card-title">NEXUS Lighting Studio 4.0 — Camadas & Timeline</div>
                <div style={{ display: "flex", gap: 8 }}>
                  <button
                    className="btn"
                    disabled={!undoStack.length}
                    onClick={() => {
                      const prev = undoStack[undoStack.length - 1];
                      if (prev) {
                        setUndoStack((s) => s.slice(0, -1));
                        setStudioLayers(prev);
                      }
                    }}
                  >
                    Desfazer
                  </button>
                  <button
                    className="btn btn-primary"
                    onClick={() => applyEffect({ effect_id: studioLayers[0]?.effect || "wave", name: "Cena Studio", palette: [activeColor] })}
                  >
                    Aplicar Cena
                  </button>
                </div>
              </div>
              {studioLayers.map((l, idx) => (
                <div key={l.id} style={{ display: "flex", gap: 10, alignItems: "center", padding: "6px 0", borderBottom: "1px solid var(--border)" }}>
                  <input
                    type="checkbox"
                    checked={l.enabled}
                    onChange={(e) => {
                      setUndoStack((s) => [...s, studioLayers]);
                      setStudioLayers((prev) => prev.map((x, i) => (i === idx ? { ...x, enabled: e.target.checked } : x)));
                    }}
                  />
                  <strong style={{ width: 150 }}>{l.name}</strong>
                  <span className="pill">{l.blend}</span>
                  <span className="muted">Opacidade: {l.opacity}%</span>
                </div>
              ))}
              <div style={{ display: "flex", gap: 12, alignItems: "center", marginTop: 8 }}>
                <span className="muted">Timeline ({timelineSec.toFixed(1)}s / 10.0s):</span>
                <input
                  type="range"
                  min={0}
                  max={10}
                  step={0.1}
                  value={timelineSec}
                  style={{ flex: 1 }}
                  onChange={(e) => setTimelineSec(Number(e.target.value))}
                />
              </div>
            </div>
          )}

          {page === "control" && (
            <div className="card">
              <div className="card-title">Control Center — ELG KAUS Wireless (MGKS)</div>
              <div className="muted">
                Software Oficial: Modos 0..6, 7 estágios DPI, Polling Rate, LOD | Hardware: RGB personalizado não confirmado
                (comunicação validada via MI_02&amp;COL02 0xFF91, 33 bytes).
              </div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                {[
                  [0, "Desligado"],
                  [1, "Estático (Modo 1)"],
                  [2, "Respiração"],
                  [3, "Espectro"],
                  [4, "Fluxo"],
                  [5, "Corrida"],
                  [6, "Neon"],
                ].map(([id, name]) => (
                  <button
                    key={String(id)}
                    className="btn"
                    onClick={async () => {
                      await fetch("/api/kaus/mode", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ mode_id: id }),
                      });
                      notify(`ELG KAUS: modo ${name} enviado.`);
                    }}
                  >
                    {id}. {name}
                  </button>
                ))}
              </div>
              <div className="card-title" style={{ marginTop: 8 }}>
                7 Estágios de DPI (Protocolo 0C 63 10)
              </div>
              <div className="bento bento-4">
                {kausDpi.map((val, i) => (
                  <div key={i} style={{ display: "flex", gap: 6, alignItems: "center" }}>
                    <input type="radio" checked={kausActiveDpi === i} onChange={() => setKausActiveDpi(i)} />
                    <input
                      type="number"
                      className="search-box"
                      style={{ width: 90 }}
                      value={val}
                      onChange={(e) => setKausDpi((prev) => prev.map((v, idx) => (idx === i ? Number(e.target.value) : v)))}
                    />
                  </div>
                ))}
              </div>
              <button
                className="btn btn-primary"
                style={{ alignSelf: "flex-start" }}
                onClick={async () => {
                  await fetch("/api/kaus/dpi", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ stages: kausDpi, active_index: kausActiveDpi }),
                  });
                  notify(`DPI atualizado (ativo: ${kausDpi[kausActiveDpi]} DPI).`);
                }}
              >
                Aplicar 7 Estágios DPI
              </button>
            </div>
          )}

          {page === "sync" && (
            <div className="card">
              <div className="card-title">NEXUS Sync 4.0 — Políticas por Dispositivo</div>
              <div className="muted">Dispositivos parcialmente compatíveis seguem sua política sem interromper os demais.</div>
              {devices.map((d) => (
                <div key={d.device_id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "6px 0", borderBottom: "1px solid var(--border)" }}>
                  <div>
                    <strong>{d.name}</strong>
                    <div className="muted">{d.backend} • {d.connection}</div>
                  </div>
                  <select className="search-box" style={{ width: 200 }} value={d.policy} onChange={(e) => updatePolicy(d.device_id, e.target.value)}>
                    <option value="sync_full">Sincronizar completamente</option>
                    <option value="native_equivalent">Efeito nativo equivalente</option>
                    <option value="keep_current">Manter configuração atual</option>
                    <option value="exclude">Excluir da sincronização</option>
                    <option value="turn_off">Desligar iluminação</option>
                  </select>
                </div>
              ))}
            </div>
          )}

          {page === "performance" && (
            <div className="bento bento-2">
              <div className="card">
                <div className="card-title">CPU & Memória</div>
                <div className="kpi-val">{metrics ? `${metrics.cpu_percent.toFixed(0)}% • ${metrics.cpu_freq_mhz ?? "N/D"} MHz` : "..."}</div>
                <div className="muted">RAM: {metrics ? `${metrics.ram_used_gb} / ${metrics.ram_total_gb} GB (${metrics.ram_percent}%)` : "..."}</div>
              </div>
              <div className="card">
                <div className="card-title">GPU & Armazenamento</div>
                <div className="kpi-val">{metrics?.gpu_name || "NVML"}</div>
                <div className="muted">
                  {metrics?.gpu_temp_c !== null && metrics?.gpu_temp_c !== undefined
                    ? `${metrics.gpu_util_percent}% • ${metrics.gpu_temp_c}°C • VRAM ${metrics.gpu_vram_used_mb}/${metrics.gpu_vram_total_mb} MB`
                    : "Sem telemetria GPU"}
                </div>
              </div>
            </div>
          )}

          {page === "lab" && (
            <div className="card">
              <div className="card-title">NEXUS Device Lab 2.0 — Diagnóstico Somente Leitura</div>
              <div className="muted">SignalRGB: {signalStatus} • OpenRGB SDK: {openrgbOk ? "Conectado (127.0.0.1:6742)" : "Inativo"}</div>
              <label style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <input type="checkbox" checked={mascotEnabled} onChange={(e) => setMascotEnabled(e.target.checked)} />
                Exibir mascote Nyx na barra lateral
              </label>
              <pre style={{ background: "var(--bg)", padding: 12, borderRadius: 6, overflow: "auto", maxHeight: 340, fontSize: 11 }}>
                {JSON.stringify(devices, null, 2)}
              </pre>
            </div>
          )}

          {page === "bridge" && bridge && (
            <div className="card">
              <div className="card-title">NEXUS Bridge — Simulador ESP32 (5V ARGB)</div>
              <div className="muted">
                Porta: {bridge.port} • Protocolo: BRG3 v{bridge.protocol} • Último frame: {bridge.last_frame || "Nenhum"}
              </div>
              {bridge.channels.map((ch) => (
                <div key={ch.channel_id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "8px 0", borderBottom: "1px solid var(--border)" }}>
                  <div>
                    <strong>{ch.name}</strong>
                    <div className="muted">{ch.led_count} LEDs • {ch.voltage} • {ch.estimated_ma} / {ch.max_ma} mA</div>
                  </div>
                  <button
                    className="btn btn-primary"
                    onClick={async () => {
                      const r = await fetch("/api/bridge/color", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ channel_id: ch.channel_id, hex: activeColor, brightness }),
                      });
                      const res = await r.json();
                      notify(res.message);
                      fetchState();
                    }}
                  >
                    Enviar {activeColor}
                  </button>
                </div>
              ))}
            </div>
          )}
        </main>
      </div>

      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}
