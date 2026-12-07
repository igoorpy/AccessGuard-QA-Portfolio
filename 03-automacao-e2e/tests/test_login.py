import pytest
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


class TestLogin:
    """CT-E2E-001: Login bem-sucedido como ADMIN e verificação do dashboard e menus da sidebar.
    CT-E2E-002: Login inválido exibindo alerta de erro na tela de login."""

    @pytest.mark.dependency(name="admin_login")
    def test_ct_e2e_001_login_admin_sucesso(self, page, base_url):
        """CT-E2E-001: Login bem-sucedido como ADMIN e verificação do dashboard e menus da sidebar."""
        login_page = LoginPage(page, base_url)
        dashboard_page = DashboardPage(page, base_url)

        # Acessa página de login
        login_page.open()

        # Realiza login como ADMIN (credenciais padrão do AccessGuard)
        login_page.login_expecting_success("admin@accessguard.com", "Admin@123")

        # Verifica se está no dashboard
        assert dashboard_page.is_on_dashboard()

        # Verifica papel do usuário
        role = dashboard_page.get_user_role()
        assert role == "ADMIN", f"Esperado ADMIN, obtido {role}"

        # Verifica status ativo
        status = dashboard_page.get_user_status()
        assert status == "ATIVO", f"Esperado ATIVO, obtido {status}"

        # Verifica menus da sidebar para ADMIN
        assert dashboard_page.is_admin_menu_visible(), "Menu Admin não visível para ADMIN"
        assert dashboard_page.is_auditoria_menu_visible(), "Menu Auditoria não visível para ADMIN"
        assert dashboard_page.is_perfil_menu_visible(), "Menu Perfil não visível"

        # Verifica ações rápidas no dashboard
        assert dashboard_page.page.locator(dashboard_page.BTN_ADMIN).is_visible()
        assert dashboard_page.page.locator(dashboard_page.BTN_AUDITORIA).is_visible()
        assert dashboard_page.page.locator(dashboard_page.BTN_PERFIL).is_visible()

    def test_ct_e2e_002_login_invalido(self, page, base_url):
        """CT-E2E-002: Login inválido exibindo alerta de erro na tela de login."""
        login_page = LoginPage(page, base_url)

        # Acessa página de login
        login_page.open()

        # Tenta login com credenciais inválidas
        error_msg = login_page.login_expecting_error("inexistente@teste.com", "senhaerrada")

        # Verifica se permanece na página de login
        assert login_page.is_on_login_page()

        # Verifica mensagem de erro
        assert error_msg is not None
        assert len(error_msg) > 0
        # Mensagens esperadas: "Usuário não encontrado", "Senha inválida", etc.