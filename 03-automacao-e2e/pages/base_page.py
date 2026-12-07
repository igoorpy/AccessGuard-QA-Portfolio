from playwright.sync_api import Page, expect


class BasePage:
    """Classe base para Page Objects com utilitários comuns."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")

    def navigate(self, path: str = "") -> None:
        """Navega para um caminho relativo à base_url."""
        url = f"{self.base_url}{path}"
        self.page.goto(url)
        self.page.wait_for_load_state("networkidle")

    def wait_for_url_contains(self, fragment: str, timeout: int = 5000) -> None:
        """Aguarda a URL conter um fragmento específico."""
        self.page.wait_for_url(f"**{fragment}**", timeout=timeout)

    def get_alert_text(self, testid: str = "alert-error") -> str | None:
        """Retorna o texto do alerta se visível."""
        alert = self.page.locator(f"[data-testid='{testid}']")
        if alert.is_visible():
            return alert.inner_text()
        return None

    def wait_for_success_alert(self, timeout: int = 5000) -> str:
        """Aguarda e retorna texto do alerta de sucesso."""
        alert = self.page.locator("[data-testid='alert-success']")
        expect(alert).to_be_visible(timeout=timeout)
        return alert.inner_text()

    def wait_for_error_alert(self, timeout: int = 5000) -> str:
        """Aguarda e retorna texto do alerta de erro."""
        alert = self.page.locator("[data-testid='alert-error']")
        expect(alert).to_be_visible(timeout=timeout)
        return alert.inner_text()

    def click_and_wait(self, selector: str, wait_for: str = "networkidle") -> None:
        """Clica e aguarda carregamento."""
        self.page.click(selector)
        self.page.wait_for_load_state(wait_for)

    def fill_field(self, selector: str, value: str) -> None:
        """Preenche campo limpando antes."""
        self.page.fill(selector, value)

    def select_option(self, selector: str, value: str) -> None:
        """Seleciona opção em select."""
        self.page.select_option(selector, value)

    def is_element_visible(self, selector: str) -> bool:
        """Verifica se elemento está visível."""
        return self.page.locator(selector).is_visible()

    def get_element_text(self, selector: str) -> str:
        """Retorna texto do elemento."""
        return self.page.locator(selector).inner_text()

    def wait_for_selector(self, selector: str, state: str = "visible", timeout: int = 5000) -> None:
        """Aguarda seletor atingir estado."""
        self.page.wait_for_selector(selector, state=state, timeout=timeout)

    def logout(self) -> None:
        """Realiza logout via formulário na sidebar."""
        self.page.locator("[data-testid='btn-logout']").click()
        self.page.wait_for_load_state("networkidle")