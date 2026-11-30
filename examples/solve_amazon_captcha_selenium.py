"""Solve the Amazon text captcha in Selenium (Python) with the CapMonster Cloud ImageToText SDK.

Usage:
    export CAPMONSTER_API_KEY=your_key
    python examples/solve_amazon_captcha_selenium.py --headed
    python examples/solve_amazon_captcha_selenium.py --url https://www.amazon.com/dp/B000000000
"""
from __future__ import annotations

import argparse
import asyncio
import time

from capmonstercloudclient import CapMonsterClient, ClientOptions
from capmonstercloudclient.requests import ImageToTextRequest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from amazon_selenium_helpers import (DEMO_URL, IMAGE_SELECTORS, INPUT_SELECTORS, SUBMIT_SELECTORS,
                                     clean_answer, first_match, is_captcha_page, require_api_key)


def run(url: str, headless: bool, attempts: int) -> None:
    client = CapMonsterClient(options=ClientOptions(api_key=require_api_key()))
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--lang=en-US")
    driver = webdriver.Chrome(options=options)
    find = lambda css: driver.find_elements(By.CSS_SELECTOR, css)  # noqa: E731
    try:
        driver.get(url)
        for attempt in range(1, attempts + 1):
            if not is_captcha_page(driver.page_source):
                print(f"no captcha, page title: {driver.title!r}")
                return
            image, _ = first_match(find, IMAGE_SELECTORS)
            field, _ = first_match(find, INPUT_SELECTORS)
            if not (image and field):
                raise SystemExit("captcha page detected, but the image or input was not found")
            # Screenshot of the element = exactly the pixels shown in this session, no second download.
            png = image.screenshot_as_png
            text = asyncio.run(client.solve_captcha(ImageToTextRequest(image_bytes=png)))["text"]
            answer = clean_answer(text)
            print(f"attempt {attempt}: recognized {text!r} -> typing {answer!r}")
            field.clear()
            field.send_keys(answer)
            button, _ = first_match(find, SUBMIT_SELECTORS)
            button.click() if button else field.send_keys(Keys.ENTER)
            time.sleep(2)
        raise SystemExit("captcha is still shown after all attempts")
    finally:
        driver.quit()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--url", default=DEMO_URL)
    p.add_argument("--headed", action="store_true")
    p.add_argument("--attempts", type=int, default=3)
    a = p.parse_args()
    run(a.url, headless=not a.headed, attempts=a.attempts)


if __name__ == "__main__":
    main()
