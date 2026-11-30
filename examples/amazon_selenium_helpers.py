"""Selectors and pure helpers for the Selenium Amazon captcha example (unit-tested)."""
from __future__ import annotations

import os
import re

DEMO_URL = "https://www.amazon.com/errors/validateCaptcha"

# Amazon has shipped a few layouts of the same page; try the selectors in order.
IMAGE_SELECTORS = ("form[action*='validateCaptcha'] img", "div.a-row img[src*='captcha']", "img[src*='/captcha/']")
INPUT_SELECTORS = ("#captchacharacters", "input[name='field-keywords']")
SUBMIT_SELECTORS = ("form[action*='validateCaptcha'] button[type='submit']",
                    "form[action*='validateCaptcha'] input[type='submit']")


def is_captcha_page(html: str) -> bool:
    return "validateCaptcha" in html and ("captchacharacters" in html or "/captcha/" in html)


def first_match(find, selectors):
    """`find(css)` returns a list of elements; give back the first hit and the selector used."""
    for css in selectors:
        found = find(css)
        if found:
            return found[0], css
    return None, None


def clean_answer(text: str) -> str:
    return re.sub(r"[^A-Z]", "", text.upper())


def require_api_key(env: dict | None = None) -> str:
    key = ((os.environ if env is None else env).get("CAPMONSTER_API_KEY") or "").strip()
    if not key:
        raise SystemExit("CAPMONSTER_API_KEY is not set. Export it first, e.g. export CAPMONSTER_API_KEY=your_key")
    return key
