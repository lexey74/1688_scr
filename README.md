# 1688 Telegram Image Search Bot

Бот принимает фото товара, ищет похожие предложения на 1688.com по изображению, сортирует по цене и надежности продавца и сохраняет результаты в `.md` файл.

## Что используется из GitHub

- `Carmenliukang/image_search_products` для поиска по изображению на 1688.com (скрипт `run.py`).
- `zhangjiancong/MarketSpider` как база по структуре выдачи 1688 и CSS-селекторам карточек товара (Selenium-скрейпинг).

## Быстрый старт

1. Клонируйте готовые решения из GitHub:

```
mkdir -p vendor

# поиск по изображению

git clone https://github.com/Carmenliukang/image_search_products vendor/image_search_products
```

2. Настройте доступы к 1688 внутри `vendor/image_search_products`.
   - Следуйте README проекта, обычно нужно указать cookie/токен.

3. Создайте виртуальное окружение и установите зависимости:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

4. Скопируйте `.env.example` в `.env` и заполните:

```
TELEGRAM_BOT_TOKEN=...
DEEPL_API_KEY=...         # опционально
COOKIE_JSON_PATH=...      # опционально (cookies для Selenium)
```

5. Запустите бота:

```
python3 bot.py
```

## Как это работает

1. Бот скачивает фото.
2. `image_search_products` получает URL выдачи 1688 по изображению.
3. Selenium открывает URL, извлекает карточки товаров и метрики продавца.
4. Формируются два списка:
   - 10 самых дешевых предложений.
   - 10 лучших по надежности продавца.
5. Результаты сохраняются в `.md` файл в `OUTPUT_DIR`.

## Примечания

- 1688 может требовать авторизацию. Укажите cookie-файл через `COOKIE_JSON_PATH`.
- Для перевода описаний можно использовать DeepL (переменные `DEEPL_API_KEY` и `DEEPL_API_URL`).
- Selenium требует установленный Chrome. `webdriver-manager` попробует скачать подходящий драйвер автоматически.

## Лицензии

См. `THIRD_PARTY_NOTICES.md`.
