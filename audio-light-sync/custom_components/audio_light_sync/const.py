"""Constants and numeric controls for Audio Light Sync."""

DOMAIN = "audio_light_sync"
CONF_LIGHT_ENTITY = "light_entity"
CONF_WEBHOOK_ID = "webhook_id"

# key: English label, minimum, maximum, step, unit, reference value
NUMBER_SETTINGS = {
    "noise_milli": ("Noise floor", 0, 30, 1, "‰", 3),
    "peak_milli": ("Minimum bass level", 1, 100, 1, "‰", 12),
    "trigger_percent": ("Pulse above AGC", 10, 95, 5, "%", 55),
    "release_percent": ("Rest below AGC", 5, 80, 5, "%", 25),
    "agc_seconds": ("AGC decay", 0.5, 5, 0.1, "s", 1.5),
    "pulse_hold_seconds": ("Minimum pulse hold", 0, 2, 0.05, "s", 0.30),
    "rest_hue": ("Rest hue", 0, 360, 5, "°", 240),
    "rest_brightness": ("Rest brightness", 1, 100, 1, "%", 10),
    "pulse_hue": ("Pulse hue", 0, 360, 5, "°", 0),
    "pulse_brightness": ("Pulse brightness", 1, 100, 1, "%", 100),
}
