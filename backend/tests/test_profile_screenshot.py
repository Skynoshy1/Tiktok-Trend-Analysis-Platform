from app.media import screenshot
from app.schemas.contracts import AnalysisReport


def test_screenshot_disabled_has_no_image_url(monkeypatch):
    monkeypatch.setattr(screenshot, "ENABLE_PROFILE_SCREENSHOT", False)
    result = screenshot.get_cached_profile_screenshot("channel")
    assert result.status == "disabled"
    assert result.image_url is None


def test_misconfigured_enabled_has_no_image_url(monkeypatch):
    monkeypatch.setattr(screenshot, "ENABLE_PROFILE_SCREENSHOT", True)
    result = screenshot.get_cached_profile_screenshot("channel")
    assert result.status == "fallback"
    assert result.image_url is None


def test_profile_screenshot_is_not_part_of_report_contract():
    assert "profile_screenshot" not in AnalysisReport.model_fields
