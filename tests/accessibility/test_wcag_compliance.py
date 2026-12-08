"""WCAG 2.2 AA accessibility compliance checks across frontend source and CSS."""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
FRONTEND_SRC = ROOT_DIR / "frontend" / "src"


def test_wcag_css_and_accessibility_controls_present():
    css = (FRONTEND_SRC / "index.css").read_text(encoding="utf-8")
    assert "focus-visible" in css
    assert "min-width: 44px" in css and "min-height: 44px" in css
    assert ".high-contrast" in css
    assert ".reduce-motion" in css

    a11y_panel = (FRONTEND_SRC / "components" / "AccessibilityPanel.jsx").read_text(encoding="utf-8")
    assert 'role="dialog"' in a11y_panel
    assert 'aria-modal="true"' in a11y_panel
    assert 'role="switch"' in a11y_panel
    assert "aria-checked" in a11y_panel

    app_jsx = (FRONTEND_SRC / "App.jsx").read_text(encoding="utf-8")
    assert "Skip to main content" in app_jsx

    chatbot_jsx = (FRONTEND_SRC / "components" / "Chatbot.jsx").read_text(encoding="utf-8")
    assert 'aria-live="polite"' in chatbot_jsx
