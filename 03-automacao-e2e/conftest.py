import os
import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page


HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"


@pytest.fixture(scope="session")
def playwright_instance():
    """Sessão do Playwright compartilhada por todos os testes."""
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance) -> Browser:
    """Navegador headless compartilhado pela sessão."""
    browser = playwright_instance.chromium.launch(headless=HEADLESS)
    yield browser
    browser.close()


@pytest.fixture
def context(browser: Browser, base_url: str) -> BrowserContext:
    """Contexto isolado por teste (cookies, localStorage, etc.)."""
    ctx = browser.new_context(
        base_url=base_url,
        viewport={"width": 1280, "height": 720},
        locale="pt-BR",
        timezone_id="America/Sao_Paulo",
    )
    yield ctx
    ctx.close()


@pytest.fixture
def page(context: BrowserContext) -> Page:
    """Página nova para cada teste."""
    pg = context.new_page()
    pg.set_default_timeout(10000)
    yield pg
    pg.close()