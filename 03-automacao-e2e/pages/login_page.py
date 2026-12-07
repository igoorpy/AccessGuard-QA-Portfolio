from pages.base_page import BasePage
from playwright.sync_api import Page, expect


class LoginPage(BasePage):
    """Page Object para a página de login."""

    URL = "/login"

    # Seletores
    EMAIL_INPUT = "[data-testid='input-email']"
    PASSWORD_INPUT = "[data-testid='input-password']"
    LOGIN_BUTTON = "[data-testid='btn-login']"
    LOGIN_FORM = "[data-testid='login-form']"
    ERROR_ALERT = "[data-testid='login-error']"
    SUCCESS_ALERT = "[data-testid='login-success']"

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)

    def open(self) -> "LoginPage":
        """Abre a página de login."""
        self.navigate(self.URL)
        expect(self.page.locator(self.LOGIN_FORM)).to_be_visible()
        return self

    def login(self, email: str, password: str) -> "LoginPage":
        """Preenche credenciais e submete o formulário."""
        self.fill_field(self.EMAIL_INPUT, email)
        self.fill_field(self.PASSWORD_INPUT, password)
        self.page.click(self.LOGIN_BUTTON)
        self.page.wait_for_load_state("networkidle")
        return self

    def login_expecting_success(self, email: str, password: str) -> None:
        """Faz login esperando redirecionamento para dashboard."""
        self.login(email, password)
        self.wait_for_url_contains("/dashboard")

    def login_expecting_error(self, email: str, password: str) -> str:
        """Faz login esperando erro e retorna mensagem."""
        self.login(email, password)
        # Na página de login, o erro tem data-testid="login-error"
        alert = self.page.locator("[data-testid='login-error']")
        expect(alert).to_be_visible(timeout=5000)
        return alert.inner_text()

    def get_error_message(self) -> str | None:
        """Retorna mensagem de erro se visível."""
        return self.get_alert_text("login-error")

    def get_success_message(self) -> str | None:
        """Retorna mensagem de sucesso se visível."""
        return self.get_alert_text("login-success")

    def is_error_visible(self) -> bool:
        """Verifica se alerta de erro está visível."""
        return self.is_element_visible(self.ERROR_ALERT)

    def is_on_login_page(self) -> bool:
        """Verifica se está na página de login."""
        return "/login" in self.page.url