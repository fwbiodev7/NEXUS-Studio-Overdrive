# NEXUS STUDIO 3.0 — PROJECT SINGULARITY
**Your hardware. Your rules.**

Plataforma desktop modular de terceira geração para gerenciamento de hardware, iluminação procedural em camadas, configuração de periféricos e monitoramento local em Windows x64.

> **Aviso:** Projeto independente, sem afiliação oficial com ELG, ASUS, Kingston, Gigabyte, Semico ou Telink.

## Executáveis Portáteis (Windows x64)
- **v3.0 (Atual):** `builds\NEXUS-STUDIO-3.0.exe`
- **v2.0 (Preservada):** `builds\NEXUS-RGB-2.0.exe`
- **v1.0 (Preservada):** `builds\NEXUS-RGB.exe`

## Pilares Implementados (v3.0)
- **NEXUS Control Center:** Gerenciamento granular de dispositivos + página dedicada ao **ELG KAUS Wireless (MGKS)** com 7 estágios de DPI, polling rate (`125..1000 Hz`), LOD, debounce, suspensão, mapeamento de botões e modos nativos (`0C 21 0B 00 00 <modo>`).
- **NEXUS Lighting Studio:** Timeline com scrubbing/play/pause/loop, keyframes com 5 curvas de easing, 7 modos de mesclagem (`normal`, `add`, `screen`, `multiply`, `overlay`, `max`, `min`), cache de quadros idênticos e composição multicamada em passo único.
- **NEXUS Library (62 Efeitos & `.nexusfx`):** 62 efeitos procedurais determinísticos + Coleção Definitiva **DARKLIGHT** (*Deus das Histórias*, *Ultimate Loki*, *Ruptura Arcana*, *Gothic Eclipse*, *Serafim Carmesim*, *Arconte*) + importação/exportação `.nexusfx` validada + migração de perfis V2→V3.
- **NEXUS Performance:** Monitoramento local somente leitura via `psutil` e NVIDIA `NVML` (CPU, GPU RTX 3050, VRAM, temperatura, energia, RAM e disco).
- **NEXUS Sync:** *Thermal Sync*, *Gaming Sync* (por executável, sem injeção), *Night Mode* e *Spatial Sync* (todos opcionais e desativados por padrão).
- **NEXUS Device Lab & Plugins:** API interna versionada (`PluginRegistry`), registro de capacidades e bandeja do sistema (`QSystemTrayIcon`).

## Execução e Testes
```powershell
python app\main.py
python -m pytest tests\ -v
```
