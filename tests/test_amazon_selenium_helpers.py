import pytest

from amazon_selenium_helpers import (IMAGE_SELECTORS, INPUT_SELECTORS, clean_answer, first_match,
                                     is_captcha_page, require_api_key)


def test_captcha_page_detection():
    assert is_captcha_page('<form action="/errors/validateCaptcha"><input id="captchacharacters"></form>')
    assert not is_captcha_page("<title>Amazon.com: Online Shopping</title>")


def test_first_match_walks_selectors_in_order():
    dom = {"div.a-row img[src*='captcha']": ["IMG"], "#captchacharacters": []}
    find = lambda css: dom.get(css, [])  # noqa: E731
    assert first_match(find, IMAGE_SELECTORS) == ("IMG", "div.a-row img[src*='captcha']")
    assert first_match(find, INPUT_SELECTORS) == (None, None)


def test_clean_answer_and_key():
    assert clean_answer("hb 7 ka-xw") == "HBKAXW"
    with pytest.raises(SystemExit):
        require_api_key({})
