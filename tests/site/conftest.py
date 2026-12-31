import os
from datetime import datetime, timezone

import pytest
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8080/")
NOW = datetime(2027, 1, 5, 9, 30, tzinfo=timezone.utc)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def context(browser):
    """A clean browser with nothing saved in it."""
    context = browser.new_context(timezone_id="Europe/London", locale="en-GB")
    context.set_default_timeout(3000)
    context.set_default_navigation_timeout(30000)  # the live site can be slow to load
    yield context
    context.close()


@pytest.fixture
def shelf(context):
    return open_shelf(context)


def open_shelf(context):
    page = context.new_page()
    page.clock.set_fixed_time(NOW)
    page.goto(BASE_URL)
    return page


def save(page, link="https://example.com/one", topic="Data AI", note="What I learned"):
    page.get_by_label("Link", exact=True).fill(link)
    page.get_by_label("Topic", exact=True).fill(topic)
    page.get_by_label("What you learned").fill(note)
    page.get_by_role("button", name="Save").click()


def entries(page):
    return page.get_by_role("list", name="Saved links").get_by_role("listitem")


def topics(page):
    return page.get_by_role("navigation", name="Topics").get_by_role("button")
