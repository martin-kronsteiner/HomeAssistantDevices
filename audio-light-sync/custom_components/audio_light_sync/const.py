"""Constants and numeric controls for Audio Light Sync."""

DOMAIN = "audio_light_sync"
CONF_LIGHT_ENTITY = "light_entity"
CONF_WEBHOOK_ID = "webhook_id"

# key: minimum, maximum, step, unit, reference value
NUMBER_SETTINGS = {
    "noise_milli": (0, 30, 1, "‰", 3),
    "peak_milli": (1, 100, 1, "‰", 12),
    "trigger_percent": (10, 95, 5, "%", 55),
    "release_percent": (5, 80, 5, "%", 25),
    "agc_seconds": (0.5, 5, 0.1, "s", 1.5),
    "pulse_hold_seconds": (0, 2, 0.05, "s", 0.30),
    "rest_hue": (0, 360, 5, "°", 240),
    "rest_brightness": (1, 100, 1, "%", 10),
    "pulse_hue": (0, 360, 5, "°", 0),
    "pulse_brightness": (1, 100, 1, "%", 100),
}
