from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


load_dotenv()


def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _get_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Config:
    token: str
    output_dir: Path
    max_results: int
    image_search_provider: str
    image_search_products_path: Path
    deepl_api_key: str | None
    deepl_api_url: str
    selenium_headless: bool
    selenium_browser: str
    chrome_binary: str | None
    chromedriver_path: str | None
    cookie_json_path: Path | None
    request_timeout: int


def load_config() -> Config:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    output_dir = Path(os.getenv("OUTPUT_DIR", "outputs")).expanduser()
    max_results = _get_int("MAX_RESULTS", 120)
    image_search_provider = os.getenv("IMAGE_SEARCH_PROVIDER", "carmenliukang").strip()
    image_search_products_path = Path(
        os.getenv("IMAGE_SEARCH_PRODUCTS_PATH", "vendor/image_search_products")
    ).expanduser()

    deepl_api_key = os.getenv("DEEPL_API_KEY")
    deepl_api_key = deepl_api_key.strip() if deepl_api_key else None
    deepl_api_url = os.getenv("DEEPL_API_URL", "https://api-free.deepl.com/v2/translate").strip()

    selenium_headless = _get_bool("SELENIUM_HEADLESS", True)
    selenium_browser = os.getenv("SELENIUM_BROWSER", "chrome").strip()
    chrome_binary = os.getenv("CHROME_BINARY")
    chrome_binary = chrome_binary.strip() if chrome_binary else None
    chromedriver_path = os.getenv("CHROMEDRIVER_PATH")
    chromedriver_path = chromedriver_path.strip() if chromedriver_path else None

    cookie_json_path = os.getenv("COOKIE_JSON_PATH")
    cookie_path = Path(cookie_json_path).expanduser() if cookie_json_path else None

    request_timeout = _get_int("REQUEST_TIMEOUT", 30)

    return Config(
        token=token,
        output_dir=output_dir,
        max_results=max_results,
        image_search_provider=image_search_provider,
        image_search_products_path=image_search_products_path,
        deepl_api_key=deepl_api_key,
        deepl_api_url=deepl_api_url,
        selenium_headless=selenium_headless,
        selenium_browser=selenium_browser,
        chrome_binary=chrome_binary,
        chromedriver_path=chromedriver_path,
        cookie_json_path=cookie_path,
        request_timeout=request_timeout,
    )
