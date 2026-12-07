import pytest
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.usuarios_page import UsuariosPage


class TestRBAC:
    """CT-E2E-003: Controle de acesso RBAC na UI."""

    def test_ct_e2e_003_rbac_colaborador_sem_menus_admin(self, page, base_url):
        """CT-E2E-003: Login como COLABORADOR verificando ausência dos menus administrativos."""
        login_page = LoginPage(page, base_url)
        dashboard_page = DashboardPage(page, base_url)

        # Login como COLABORADOR (criado via setup ou já existente)
        login_page.open()
        login_page.login_expecting_success("colab@accessguard.com", "Colab@123")

        # Verifica se está no dashboard
        assert dashboard_page.is_on_dashboard()

        # Verifica papel do usuário
        role = dashboard_page.get_user_role()
        assert role == "COLABORADOR", f"Esperado COLABORADOR, obtido {role}"

        # Verifica que menus administrativos NÃO estão visíveis
        assert not dashboard_page.is_admin_menu_visible(), "Menu Admin visível para COLABORADOR (não deveria)"
        assert not dashboard_page.is_auditoria_menu_visible(), "Menu Auditoria visível para COLABORADOR (não deveria)"
        assert dashboard_page.is_perfil_menu_visible(), "Menu Perfil não visível para COLABORADOR"

        # Verifica que ações rápidas admin não estão no dashboard
        assert not dashboard_page.page.locator(dashboard_page.BTN_ADMIN).is_visible()
        assert not dashboard_page.page.locator(dashboard_page.BTN_AUDITORIA).is_visible()
        assert dashboard_page.page.locator(dashboard_page.BTN_PERFIL).is_visible()

    def test_ct_e2e_003_rbac_colaborador_bloqueio_acesso_direto_admin(self, page, base_url):
        """CT-E2E-003: Bloqueio 403 ao acessar /admin/usuarios diretamente como COLABORADOR."""
        login_page = LoginPage(page, base_url)
        dashboard_page = DashboardPage(page, base_url)
        usuarios_page = UsuariosPage(page, base_url)

        # Login como COLABORADOR
        login_page.open()
        login_page.login_expecting_success("colab@accessguard.com", "Colab@123")

        # Tenta acessar /admin/usuarios diretamente
        usuarios_page.navigate("/admin/usuarios")

        # Verifica se foi redirecionado para 403 ou login
        # O AccessGuard retorna 403 para acesso não autorizado
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)  # Aguarda renderização

        # Verifica se NÃO consegue acessar a página de administração
        # O requisito é que COLABORADOR não veja o conteúdo admin
        current_url = page.url
        page_content = page.content()

        # Verifica que NÃO está na página de admin (sem heading "Administração de Usuários" e sem tabela)
        is_admin_page = page.locator("h1:has-text('Administração de Usuários')").is_visible() or \
                        page.locator("[data-testid='tabela-usuarios']").is_visible()

        # O AccessGuard pode retornar 403, 404, ou redirecionar - o importante é não mostrar conteúdo admin
        assert not is_admin_page, \
            f"COLABORADOR conseguiu acessar conteúdo de /admin/usuarios diretamente. URL: {current_url}"