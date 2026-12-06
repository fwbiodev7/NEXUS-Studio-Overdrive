"""Brazilian Portuguese (PT-BR) localization strings for NEXUS RGB 2.0."""

PT_BR = {
    "app_title": "NEXUS RGB 2.0 — Central Universal de Iluminação",
    "nav_home": "Início",
    "nav_setup": "Meu Setup",
    "nav_lighting": "Iluminação",
    "nav_devices": "Dispositivos",
    "nav_effects": "Efeitos",
    "nav_profiles": "Perfis",
    "nav_integrations": "Integrações",
    "nav_diagnostics": "Diagnóstico",
    "nav_settings": "Configurações",
    "status_preview": "PRÉVIA",
    "status_pending": "PENDENTE",
    "status_sent": "ENVIADO",
    "status_acknowledged": "CONFIRMADO (HID)",
    "status_verified": "VERIFICADO",
    "status_unsupported": "NÃO SUPORTADO",
    "status_failed": "FALHA",
    "cap_supported": "Suportado",
    "cap_partial": "Parcial",
    "cap_pending_validation": "Pendente de validação",
    "cap_unsupported": "Não suportado",
    "cap_unknown": "Desconhecido",
}


def translate_status(val: str) -> str:
    return PT_BR.get(f"status_{val}", val.upper())


def translate_cap(val: str) -> str:
    return PT_BR.get(f"cap_{val}", val)
