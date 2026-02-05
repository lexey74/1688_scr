from __future__ import annotations

import asyncio
from pathlib import Path
import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from src.config import load_config
from src.image_search import get_search_url, ImageSearchError
from src.scrape import scrape_search_page, Offer
from src.selection import select_cheapest, select_top_rated
from src.translate import translate
from src.output import write_markdown


logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger("1688-bot")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Отправьте фото товара, и я подберу предложения с 1688.com."
    )


def _translate_offers(offers: list[Offer], config) -> dict[str, str]:
    unique: list[Offer] = []
    seen: set[str] = set()
    for offer in offers:
        if offer.url in seen:
            continue
        seen.add(offer.url)
        unique.append(offer)

    texts = [o.title_cn for o in unique]
    try:
        translated = translate(texts, config.deepl_api_key, config.deepl_api_url, config.request_timeout)
    except Exception as exc:
        LOGGER.warning("Translation failed: %s", exc)
        translated = texts

    return {offer.url: translated[idx] if idx < len(translated) else offer.title_cn for idx, offer in enumerate(unique)}


def _process_image(image_path: Path, config) -> Path:
    search_url = get_search_url(
        provider=config.image_search_provider,
        image_path=image_path,
        repo_path=config.image_search_products_path,
        timeout=config.request_timeout,
    )

    offers = scrape_search_page(
        search_url=search_url,
        max_results=config.max_results,
        headless=config.selenium_headless,
        chrome_binary=config.chrome_binary,
        chromedriver_path=config.chromedriver_path,
        cookie_json_path=config.cookie_json_path,
        timeout=config.request_timeout,
    )

    if not offers:
        raise RuntimeError("No offers found on 1688 search page.")

    cheapest = select_cheapest(offers, limit=10)
    top_rated = select_top_rated(offers, limit=10)

    translations = _translate_offers(cheapest + top_rated, config)

    output_file = write_markdown(
        output_dir=config.output_dir,
        filename_prefix="offers",
        cheapest=cheapest,
        top_rated=top_rated,
        translations=translations,
    )
    return output_file


async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    config = context.bot_data["config"]

    if not update.message or not update.message.photo:
        return

    await update.message.reply_text("Обрабатываю фото, это может занять пару минут...")

    photo = update.message.photo[-1]
    file = await photo.get_file()

    temp_dir = Path("tmp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    image_path = temp_dir / f"{file.file_unique_id}.jpg"

    await file.download_to_drive(custom_path=str(image_path))

    try:
        output_path = await asyncio.to_thread(_process_image, image_path, config)
    except ImageSearchError as exc:
        await update.message.reply_text(f"Ошибка поиска по фото: {exc}")
        return
    except Exception as exc:
        await update.message.reply_text(f"Ошибка обработки: {exc}")
        return

    with open(output_path, "rb") as handle:
        await update.message.reply_document(document=handle)


def main() -> None:
    config = load_config()
    if not config.token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is required")

    app = Application.builder().token(config.token).build()
    app.bot_data["config"] = config

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))

    app.run_polling(close_loop=False)


if __name__ == "__main__":
    main()
