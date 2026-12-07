from pages.base_page import BasePage
from playwright.sync_api import Page, expect


class DashboardPage(BasePage):
    """Page Object para a página de dashboard."""

    URL = "/dashboard"

    # Seletores
    USER_BADGE = ".badge-role-admin, .badge-role-auditor, .badge-role-colaborador"
    STATUS_BADGE = ".badge-status-ativo, .badge-status-bloqueado"
    BTN_VER_PERFIL = "[data-testid='btn-ver-perfil']"
    BTN_PERFIL = "[data-testid='btn-perfil']"
    BTN_ADMIN = "[data-testid='btn-admin']"
    BTN_AUDITORIA = "[data-testid='btn-auditoria']"
    NAV_DASHBOARD = "[data-testid='nav-dashboard']"
    NAV_ADMIN = "[data-testid='nav-admin']"
    NAV_AUDITORIA = "[data-testid='nav-auditoria']"
    NAV_PERFIL = "[data-testid='nav-perfil']"
    BTN_LOGOUT = "[data-testid='btn-logout']"
    LOGOUT_FORM = "[data-testid='logout-form']"
    ALERT_SUCCESS = "[data-testid='alert-success']"

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)

    def open(self) -> "DashboardPage":
        """Abre o dashboard."""
        self.navigate(self.URL)
        expect(self.page.locator("h1:has-text('Dashboard')")).to_be_visible()
        return self

    def get_user_role(self) -> str:
        """Retorna o papel do usuário logado."""
        badge = self.page.locator(self.USER_BADGE).first
        expect(badge).to_be_visible()
        return badge.inner_text().strip()

    def get_user_status(self) -> str:
        """Retorna o status do usuário."""
        badge = self.page.locator(self.STATUS_BADGE).first
        expect(badge).to_be_visible()
        return badge.inner_text().strip()

    def get_failed_attempts(self) -> int:
        """Retorna número de tentativas falhas."""
        text = self.page.locator("p:has-text('Tentativas Falhas')").locator("..").locator("p.fw-semibold").inner_text()
        return int(text.strip())

    def click_ver_perfil(self) -> None:
        """Clica no botão Ver Perfil do card principal."""
        self.click_and_wait(self.BTN_VER_PERFIL)

    def click_perfil_action(self) -> None:
        """Clica na ação rápida Meu Perfil."""
        self.click_and_wait(self.BTN_PERFIL)

    def click_admin_action(self) -> None:
        """Clica na ação rápida Admin Usuários."""
        self.click_and_wait(self.BTN_ADMIN)

    def click_auditoria_action(self) -> None:
        """Clica na ação rápida Auditoria."""
        self.click_and_wait(self.BTN_AUDITORIA)

    def is_admin_menu_visible(self) -> bool:
        """Verifica se menu Admin está visível na sidebar."""
        return self.is_element_visible(self.NAV_ADMIN)

    def is_auditoria_menu_visible(self) -> bool:
        """Verifica se menu Auditoria está visível na sidebar."""
        return self.is_element_visible(self.NAV_AUDITORIA)

    def is_perfil_menu_visible(self) -> bool:
        """Verifica se menu Perfil está visível na sidebar."""
        return self.is_element_visible(self.NAV_PERFIL)

    def navigate_to_admin(self) -> None:
        """Navega para admin via sidebar."""
        self.click_and_wait(self.NAV_ADMIN)

    def navigate_to_auditoria(self) -> None:
        """Navega para auditoria via sidebar."""
        self.click_and_wait(self.NAV_AUDITORIA)

    def navigate_to_perfil(self) -> None:
        """Navega para perfil via sidebar."""
        self.click_and_wait(self.NAV_PERFIL)

    def logout(self) -> None:
        """Realiza logout."""
        self.page.locator(self.BTN_LOGOUT).click()
        self.page.wait_for_load_state("networkidle")
        # Aguarda redirecionamento para login
        self.page.wait_for_url("**/login**", timeout=10000)

    def is_on_dashboard(self) -> bool:
        """Verifica se está no dashboard."""
        return "/dashboard" in self.page.url