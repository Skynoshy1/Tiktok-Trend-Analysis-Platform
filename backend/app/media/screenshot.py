import os

from app.schemas.contracts import ProfileScreenshotOut

ENABLE_PROFILE_SCREENSHOT = os.getenv("ENABLE_PROFILE_SCREENSHOT", "false").lower() == "true"


def get_cached_profile_screenshot(username: str) -> ProfileScreenshotOut:
    """Return a safe unavailable state until capture and file serving are implemented."""
    del username
    return ProfileScreenshotOut(
        status="fallback" if ENABLE_PROFILE_SCREENSHOT else "disabled",
        image_url=None,
        captured_at=None,
        message="Profile screenshot unavailable; use verified video thumbnails and the TikTok profile link.",
    )
