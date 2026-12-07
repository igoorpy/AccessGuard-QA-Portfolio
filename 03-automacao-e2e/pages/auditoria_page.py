from pages.base_page import BasePage
from playwright.sync_api import Page, expect


class AuditoriaPage(BasePage):
    """Page Object para a página de auditoria."""

    URL = "/auditoria"

    # Seletores
    FILTROS_FORM = "[data-testid='filtros-form']"
    INPUT_EMAIL = "[data-testid='input-email']"
    SELECT_EVENTO = "[data-testid='select-evento']"
    INPUT_IP = "[data-testid='input-ip']"
    INPUT_DATA_INICIO = "[data-testid='input-data-inicio']"
    INPUT_DATA_FIM = "[data-testid='input-data-fim']"
    BTN_FILTRAR = "[data-testid='btn-filtrar']"
    BTN_LIMPAR_FILTROS = "[data-testid='btn-limpar-filtros']"
    TABELA_LOGS = "[data-testid='tabela-logs']"
    LOG_ROW = "[data-testid='log-row']"
    PAGE_FIRST = "[data-testid='page-first']"
    PAGE_PREV = "[data-testid='page-prev']"
    PAGE_NEXT = "[data-testid='page-next']"
    PAGE_LAST = "[data-testid='page-last']"

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)

    def open(self) -> "AuditoriaPage":
        """Abre a página de auditoria."""
        self.navigate(self.URL)
        expect(self.page.locator("h1:has-text('Auditoria de Acessos')")).to_be_visible()
        return self

    def filter_by_email(self, email: str) -> "AuditoriaPage":
        """Filtra por email."""
        self.fill_field(self.INPUT_EMAIL, email)
        self.click_and_wait(self.BTN_FILTRAR)
        return self

    def filter_by_evento(self, evento: str) -> "AuditoriaPage":
        """Filtra por tipo de evento."""
        self.select_option(self.SELECT_EVENTO, evento)
        self.click_and_wait(self.BTN_FILTRAR)
        return self

    def filter_by_ip(self, ip: str) -> "AuditoriaPage":
        """Filtra por IP."""
        self.fill_field(self.INPUT_IP, ip)
        self.click_and_wait(self.BTN_FILTRAR)
        return self

    def filter_by_date_range(self, inicio: str, fim: str) -> "AuditoriaPage":
        """Filtra por intervalo de datas (formato YYYY-MM-DD)."""
        self.fill_field(self.INPUT_DATA_INICIO, inicio)
        self.fill_field(self.INPUT_DATA_FIM, fim)
        self.click_and_wait(self.BTN_FILTRAR)
        return self

    def clear_filters(self) -> "AuditoriaPage":
        """Limpa todos os filtros."""
        self.click_and_wait(self.BTN_LIMPAR_FILTROS)
        return self

    def get_log_rows(self):
        """Retorna todas as linhas de log visíveis."""
        return self.page.locator(self.LOG_ROW)

    def get_log_count(self) -> int:
        """Retorna número de logs visíveis."""
        return self.get_log_rows().count()

    def get_first_log_evento(self) -> str:
        """Retorna evento do primeiro log."""
        row = self.get_log_rows().first
        badge = row.locator("td:nth-child(4) .badge")
        expect(badge).to_be_visible()
        return badge.inner_text().strip()

    def get_first_log_email(self) -> str:
        """Retorna email do primeiro log."""
        row = self.get_log_rows().first
        return row.locator("td:nth-child(2)").inner_text().strip()

    def get_first_log_ip(self) -> str:
        """Retorna IP do primeiro log."""
        row = self.get_log_rows().first
        return row.locator("td:nth-child(3)").inner_text().strip()

    def get_first_log_detalhes(self) -> str:
        """Retorna detalhes do primeiro log."""
        row = self.get_log_rows().first
        return row.locator("td:nth-child(5)").inner_text().strip()

    def is_on_auditoria_page(self) -> bool:
        """Verifica se está na página de auditoria."""
        return "/auditoria" in self.page.url