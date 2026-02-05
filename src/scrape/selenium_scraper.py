from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import math
import re
import time
from typing import Iterable

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


@dataclass
class Offer:
    url: str
    title_cn: str
    price_text: str
    price_min: float | None
    seller_name: str
    seller_url: str
    seller_score: float
    seller_signals: str


def _parse_price(price_text: str) -> float | None:
    if not price_text:
        return None
    nums = re.findall(r"\d+(?:\.\d+)?", price_text.replace(",", ""))
    if not nums:
        return None
    try:
        return float(nums[0])
    except ValueError:
        return None


def _parse_signals(text: str) -> tuple[float, str]:
    trade_count = None
    repurchase = None
    rating = None

    trade_match = re.search(r"成交\s*(\d+(?:\.\d+)?)", text)
    if trade_match:
        trade_count = float(trade_match.group(1))

    repurchase_match = re.search(r"回头率\s*(\d+(?:\.\d+)?)%", text)
    if repurchase_match:
        repurchase = float(repurchase_match.group(1))

    rating_match = re.search(r"评分\s*(\d+(?:\.\d+)?)", text)
    if rating_match:
        rating = float(rating_match.group(1))

    score = 0.0
    signals = []

    if trade_count is not None:
        score += min(50.0, math.log10(trade_count + 1) * 10)
        signals.append(f"成交 {trade_count:g}")
    if repurchase is not None:
        score += repurchase * 1.5
        signals.append(f"回头率 {repurchase:g}%")
    if rating is not None:
        score += rating * 10
        signals.append(f"评分 {rating:g}")

    if "实力商家" in text:
        score += 5
        signals.append("实力商家")
    if "诚信通" in text:
        score += 3
        signals.append("诚信通")
    if "金牌" in text:
        score += 2
        signals.append("金牌")

    return score, "; ".join(signals)


def _safe_text(element) -> str:
    try:
        return element.text.strip()
    except Exception:
        return ""


def _safe_attr(element, name: str) -> str:
    try:
        value = element.get_attribute(name)
        return value.strip() if value else ""
    except Exception:
        return ""


def _load_cookies(driver, cookie_path: Path, base_url: str) -> None:
    if not cookie_path.exists():
        return
    try:
        cookies = json.loads(cookie_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return
    if not isinstance(cookies, list):
        return

    driver.get(base_url)
    time.sleep(1)
    for cookie in cookies:
        if not isinstance(cookie, dict):
            continue
        cookie = dict(cookie)
        if "expiry" in cookie:
            try:
                cookie["expiry"] = int(cookie["expiry"])
            except Exception:
                cookie.pop("expiry", None)
        for key in ["sameSite", "storeId", "id"]:
            cookie.pop(key, None)
        try:
            driver.add_cookie(cookie)
        except WebDriverException:
            continue


def _build_driver(headless: bool, chrome_binary: str | None, chromedriver_path: str | None):
    options = ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1400,900")
    options.add_argument("--lang=zh-CN")
    if chrome_binary:
        options.binary_location = chrome_binary

    if chromedriver_path:
        service = ChromeService(executable_path=chromedriver_path)
    else:
        service = ChromeService(ChromeDriverManager().install())

    return webdriver.Chrome(service=service, options=options)


def _extract_offer(item) -> Offer | None:
    try:
        title = _safe_text(
            item.find_element(
                By.CSS_SELECTOR,
                "div.mojar-element-title a div",
            )
        )
    except Exception:
        title = ""

    try:
        price_text = _safe_text(
            item.find_element(
                By.CSS_SELECTOR,
                "div.mojar-element-price .price",
            )
        )
    except Exception:
        price_text = ""

    try:
        seller_name = _safe_text(
            item.find_element(
                By.CSS_SELECTOR,
                "div.mojar-element-company .company-name a div",
            )
        )
    except Exception:
        seller_name = ""

    try:
        seller_url = _safe_attr(
            item.find_element(
                By.CSS_SELECTOR,
                "div.mojar-element-company .company-name a",
            ),
            "href",
        )
    except Exception:
        seller_url = ""

    try:
        offer_url = _safe_attr(
            item.find_element(By.CSS_SELECTOR, "div.img-container a"), "href"
        )
    except Exception:
        offer_url = ""

    card_text = _safe_text(item)
    seller_score, seller_signals = _parse_signals(card_text)

    price_min = _parse_price(price_text)

    if not offer_url:
        return None

    return Offer(
        url=offer_url,
        title_cn=title,
        price_text=price_text,
        price_min=price_min,
        seller_name=seller_name,
        seller_url=seller_url,
        seller_score=seller_score,
        seller_signals=seller_signals,
    )


def scrape_search_page(
    search_url: str,
    max_results: int,
    headless: bool,
    chrome_binary: str | None,
    chromedriver_path: str | None,
    cookie_json_path: Path | None,
    timeout: int,
) -> list[Offer]:
    driver = _build_driver(headless, chrome_binary, chromedriver_path)
    try:
        if cookie_json_path:
            _load_cookies(driver, cookie_json_path, "https://www.1688.com/")

        driver.get(search_url)
        try:
            WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "#sm-offer-list"))
            )
        except TimeoutException:
            pass

        # Trigger lazy loading
        for _ in range(4):
            driver.execute_script("window.scrollBy(0, 1000)")
            time.sleep(1)

        items = driver.find_elements(By.CSS_SELECTOR, "#sm-offer-list > div")
        offers: list[Offer] = []
        for item in items:
            offer = _extract_offer(item)
            if not offer:
                continue
            offers.append(offer)
            if len(offers) >= max_results:
                break
        return offers
    finally:
        driver.quit()
