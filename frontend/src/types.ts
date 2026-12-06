export interface DeviceInfo {
  device_id: string;
  name: string;
  category: string;
  backend: string;
  connection: string;
  controllable: boolean;
  hardware_key: string;
  zones: string[];
  capabilities: Record<string, string>;
  notes: string;
  policy: string;
}

export interface SystemMetrics {
  cpu_percent: number;
  cpu_freq_mhz: number | null;
  cpu_cores: number;
  ram_percent: number;
  ram_used_gb: number;
  ram_total_gb: number;
  disk_percent: number;
  disk_free_gb: number;
  gpu_name: string | null;
  gpu_util_percent: number | null;
  gpu_temp_c: number | null;
  gpu_vram_used_mb: number | null;
  gpu_vram_total_mb: number | null;
  gpu_power_w: number | null;
}

export interface NexusWorld {
  world_id: string;
  name: string;
  collection: string;
  palette: string[];
  effect_id: string;
  accent_hex: string;
  mood: string;
}

export interface EffectDef {
  effect_id: string;
  name: string;
  category: string;
  palette: string[];
  default_speed: number;
  description: string;
}

export interface BridgeChannel {
  channel_id: number;
  name: string;
  led_count: number;
  voltage: string;
  max_ma: number;
  estimated_ma: number;
  current_hex: string;
  brightness: number;
}

export interface BridgeSnapshot {
  connected: boolean;
  port: string;
  protocol: string;
  last_frame: string;
  channels: BridgeChannel[];
}
