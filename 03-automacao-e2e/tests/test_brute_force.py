import pytest
import time
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.usuarios_page import UsuariosPage


class TestBruteForce:
    """CT-E2E-004: Fluxo completo de Força Bruta e Desbloqueio."""

    def test_ct_e2e_004_forca_bruta_e_desbloqueio(self, page, base_url, browser):
        """CT-E2E-004: Criar usuário dinâmico via UI como ADMIN -> errar senha 3 vezes em sessão limpa até bloquear ->
        logar como ADMIN, desbloquear o usuário e validar reativação."""

        # Credenciais do usuário de teste único para este teste
        test_email = f"teste_brute_{int(time.time())}@teste.com"
        test_nome = "Usuario Teste Brute Force"
        test_senha_correta = "Senha@123"
        test_senha_errada = "SenhaErrada@123"

        login_page = LoginPage(page, base_url)
        dashboard_page = DashboardPage(page, base_url)
        usuarios_page = UsuariosPage(page, base_url)

        # ===== PASSO 1: Login como ADMIN e criar usuário de teste =====
        login_page.open()
        login_page.login_expecting_success("admin@accessguard.com", "Admin@123")
        assert dashboard_page.is_on_dashboard()

        # Navega para admin/usuarios
        dashboard_page.navigate_to_admin()
        assert usuarios_page.is_on_usuarios_page()

        # Cria novo usuário
        print(f"Creating user: {test_email}")
        usuarios_page.create_usuario(
            email=test_email,
            nome=test_nome,
            role="COLABORADOR",
            status="ATIVO",
            senha=test_senha_correta
        )
        print(f"User created successfully")

        # Verifica se usuário foi criado e está ATIVO
        assert usuarios_page.usuario_exists(test_email)
        status = usuarios_page.get_usuario_status(test_email)
        assert status == "ATIVO", f"Usuário criado com status {status}, esperado ATIVO"

        # ===== PASSO 2: Nova sessão limpa - tentar login com senha errada 3 vezes =====
        # Cria novo contexto (simula navegador limpo) - NÃO fecha o contexto original
        new_context = browser.new_context(
            base_url=base_url,
            viewport={"width": 1280, "height": 720},
            locale="pt-BR",
            timezone_id="America/Sao_Paulo",
        )
        new_page = new_context.new_page()
        new_page.set_default_timeout(10000)

        new_login_page = LoginPage(new_page, base_url)
        new_login_page.open()

        # Tentativa 1
        new_login_page.login(test_email, test_senha_errada)
        assert new_login_page.is_on_login_page()
        error1 = new_login_page.get_error_message()
        assert error1 is not None

        # Tentativa 2
        new_login_page.login(test_email, test_senha_errada)
        assert new_login_page.is_on_login_page()
        error2 = new_login_page.get_error_message()
        assert error2 is not None

        # Tentativa 3 - deve bloquear a conta
        new_login_page.login(test_email, test_senha_errada)
        assert new_login_page.is_on_login_page()
        error3 = new_login_page.get_error_message()
        assert error3 is not None
        # Verifica mensagem de conta bloqueada
        assert "bloquead" in error3.lower() or "tentativa" in error3.lower(), f"Mensagem inesperada: {error3}"

        # Verifica que login com senha correta agora falha (conta bloqueada)
        new_login_page.login(test_email, test_senha_correta)
        assert new_login_page.is_on_login_page()
        error_bloqueado = new_login_page.get_error_message()
        assert error_bloqueado is not None
        assert "bloquead" in error_bloqueado.lower(), f"Conta não bloqueada corretamente: {error_bloqueado}"

        new_context.close()

        # ===== PASSO 3: Login como ADMIN novamente e desbloquear usuário =====
        # Usa a página original (ainda logada como ADMIN)
        dashboard_page.navigate_to_admin()
        assert usuarios_page.is_on_usuarios_page()

        # Debug: check user status after brute force
        usuarios_page.search(test_email)
        status_before = usuarios_page.get_usuario_status(test_email)
        print(f"User status after brute force: {status_before}")
        tentativas_before = usuarios_page.get_usuario_tentativas(test_email)
        print(f"User tentativas after brute force: {tentativas_before}")

        # Verifica que usuário está BLOQUEADO na tabela
        status_bloqueado = usuarios_page.get_usuario_status(test_email)
        assert status_bloqueado == "BLOQUEADO", f"Usuário não está bloqueado na tabela: {status_bloqueado}"

        tentativas = usuarios_page.get_usuario_tentativas(test_email)
        assert tentativas >= 3, f"Tentativas não registradas corretamente: {tentativas}"

        # Desbloqueia o usuário
        usuarios_page.click_desbloquear(test_email)

        # Verifica se usuário está ATIVO novamente
        status_ativo = usuarios_page.get_usuario_status(test_email)
        assert status_ativo == "ATIVO", f"Usuário não desbloqueado: {status_ativo}"

        # ===== PASSO 4: Nova sessão limpa - validar reativação com senha correta =====
        final_context = browser.new_context(
            base_url=base_url,
            viewport={"width": 1280, "height": 720},
            locale="pt-BR",
            timezone_id="America/Sao_Paulo",
        )
        final_page = final_context.new_page()
        final_page.set_default_timeout(10000)

        final_login_page = LoginPage(final_page, base_url)
        final_login_page.open()

        # Login com senha correta deve funcionar agora
        final_login_page.login_expecting_success(test_email, test_senha_correta)

        final_dashboard_page = DashboardPage(final_page, base_url)
        assert final_dashboard_page.is_on_dashboard()

        role = final_dashboard_page.get_user_role()
        assert role == "COLABORADOR"

        status = final_dashboard_page.get_user_status()
        assert status == "ATIVO"

        final_context.close()