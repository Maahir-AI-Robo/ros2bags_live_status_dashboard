"""
Theme Definitions

Predefined color schemes and styles:
- Dark (default)
- Light
- Solarized
- High Contrast
"""

from dataclasses import dataclass
from typing import Dict

@dataclass
class ThemeColors:
    """Theme color palette"""
    
    primary: str
    secondary: str
    background: str
    surface: str
    on_surface: str
    accent: str
    error: str
    warning: str
    success: str


# Dark theme (default)
DARK_COLORS = ThemeColors(
    primary="#0d7377",
    secondary="#14919b",
    background="#2b2b2b",
    surface="#3d3d3d",
    on_surface="#e0e0e0",
    accent="#14f9ff",
    error="#ff6b6b",
    warning="#ffa500",
    success="#51cf66"
)

# Light theme
LIGHT_COLORS = ThemeColors(
    primary="#0d7377",
    secondary="#14919b",
    background="#f5f5f5",
    surface="#ffffff",
    on_surface="#2b2b2b",
    accent="#14f9ff",
    error="#ff6b6b",
    warning="#ffa500",
    success="#51cf66"
)

# Solarized theme
SOLARIZED_COLORS = ThemeColors(
    primary="#268bd2",
    secondary="#2aa198",
    background="#fdf6e3",
    surface="#eee8d5",
    on_surface="#657b83",
    accent="#b58900",
    error="#dc322f",
    warning="#cb4b16",
    success="#859900"
)

# High contrast
HIGHCONTRAST_COLORS = ThemeColors(
    primary="#000000",
    secondary="#111111",
    background="#ffffff",
    surface="#eeeeee",
    on_surface="#000000",
    accent="#ffff00",
    error="#ff0000",
    warning="#ff8800",
    success="#00cc00"
)

THEMES: Dict[str, ThemeColors] = {
    "dark": DARK_COLORS,
    "light": LIGHT_COLORS,
    "solarized": SOLARIZED_COLORS,
    "high_contrast": HIGHCONTRAST_COLORS,
}
