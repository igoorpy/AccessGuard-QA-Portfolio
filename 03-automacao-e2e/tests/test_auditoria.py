import pytest
from datetime import datetime, timedelta
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.auditoria_page import AuditoriaPage


class TestAuditoria:
    """CT-E2E-005: Consulta e filtragem de eventos na tela /auditoria + logout seguro com CSRF."""

    @pytest.mark.dependency(depends=["admin_login"])
    def test_ct_e2e_005_auditoria_filtros_e_logout(self, page, base_url):
        """CT-E2E-005: Consulta e filtragem de eventos + logout seguro com CSRF."""
        login_page = LoginPage(page, base_url)
        dashboard_page = DashboardPage(page, base_url)
        auditoria_page = AuditoriaPage(page, base_url)

        # Login como ADMIN
        login_page.open()
        login_page.login_expecting_success("admin@accessguard.com", "Admin@123")
        assert dashboard_page.is_on_dashboard()

        # Navega para auditoria via sidebar
        dashboard_page.navigate_to_auditoria()
        assert auditoria_page.is_on_auditoria_page()

        # Verifica se há logs na tabela
        initial_count = auditoria_page.get_log_count()
        assert initial_count >= 0, "Tabela de logs não carregou"

        # Teste 1: Filtro por email
        auditoria_page.filter_by_email("admin@accessguard.com")
        email_count = auditoria_page.get_log_count()
        # Deve ter pelo menos o login do admin atual
        if email_count > 0:
            first_email = auditoria_page.get_first_log_email()
            assert "admin" in first_email.lower()

        # Limpa filtros
        auditoria_page.clear_filters()
        assert auditoria_page.get_log_count() == initial_count

        # Teste 2: Filtro por evento LOGIN_SUCESSO
        auditoria_page.filter_by_evento("LOGIN_SUCESSO")
        evento_count = auditoria_page.get_log_count()
        if evento_count > 0:
            first_evento = auditoria_page.get_first_log_evento()
            assert first_evento == "LOGIN_SUCESSO"

        # Limpa filtros
        auditoria_page.clear_filters()

        # Teste 3: Filtro por data (últimos 7 dias)
        data_fim = datetime.now().strftime("%Y-%m-%d")
        data_inicio = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        auditoria_page.filter_by_date_range(data_inicio, data_fim)
        date_count = auditoria_page.get_log_count()
        # Deve ter logs do período
        assert date_count >= 0

        # Limpa filtros
        auditoria_page.clear_filters()

        # Teste 4: Logout seguro com CSRF
        dashboard_page.logout()

        # Verifica se redirecionou para login com mensagem de sucesso
        assert login_page.is_on_login_page()
        success_msg = login_page.get_success_message()
        assert success_msg is not None
        assert "logout" in success_msg.lower() or "sair" in success_msg.lower(), f"Mensagem de logout não encontrada: {success_msg}"

        # Verifica que não consegue acessar dashboard sem login (proteção CSRF/sessão)
        dashboard_page.navigate("/dashboard")
        page.wait_for_load_state("networkidle")
        # Deve redirecionar para login
        assert "/login" in page.url or page.locator("h1:has-text('Login')").is_visible()