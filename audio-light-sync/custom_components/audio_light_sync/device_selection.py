"""Validate the light selected for hue and brightness commands."""

COLOR_MODES = frozenset({"hs", "xy", "rgb", "rgbw", "rgbww"})


def supports_color(state) -> bool:
    """Reject absent and white-only light entities."""
    if state is None:
        return False
    modes = state.attributes.get("supported_color_modes") or ()
    return isinstance(modes, (list, tuple, set, frozenset)) and bool(COLOR_MODES.intersection(modes))
