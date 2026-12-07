from pages.base_page import BasePage
from playwright.sync_api import Page, expect
import re


class UsuariosPage(BasePage):
    """Page Object para a página de administração de usuários."""

    URL = "/admin/usuarios"

    # Seletores
    BTN_NOVO_USUARIO = "[data-testid='btn-novo-usuario']"
    SEARCH_FORM = "[data-testid='search-form']"
    INPUT_SEARCH = "[data-testid='input-search']"
    BTN_SEARCH = "[data-testid='btn-search']"
    BTN_LIMPAR = "[data-testid='btn-limpar']"
    TABELA_USUARIOS = "[data-testid='tabela-usuarios']"
    USUARIO_ROW = "[data-testid='usuario-row']"
    BTN_EDITAR = "[data-testid='btn-editar']"
    BTN_DESBLOQUEAR = "[data-testid='btn-desbloquear']"
    BTN_VOLTAR = "[data-testid='btn-voltar']"
    BTN_CANCELAR = "[data-testid='btn-cancelar']"
    BTN_SALVAR = "[data-testid='btn-salvar']"
    USUARIO_FORM = "[data-testid='usuario-form']"
    INPUT_EMAIL = "[data-testid='input-email']"
    INPUT_NOME = "[data-testid='input-nome']"
    SELECT_ROLE = "[data-testid='select-role']"
    SELECT_STATUS = "[data-testid='select-status']"
    INPUT_SENHA = "[data-testid='input-senha']"
    PAGE_FIRST = "[data-testid='page-first']"
    PAGE_PREV = "[data-testid='page-prev']"
    PAGE_NEXT = "[data-testid='page-next']"
    PAGE_LAST = "[data-testid='page-last']"

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)

    def open(self) -> "UsuariosPage":
        """Abre a página de usuários."""
        self.navigate(self.URL)
        expect(self.page.locator("h1:has-text('Administração de Usuários')")).to_be_visible()
        return self

    def click_novo_usuario(self) -> "UsuariosPage":
        """Clica no botão Novo Usuário."""
        self.click_and_wait(self.BTN_NOVO_USUARIO)
        expect(self.page.locator(self.USUARIO_FORM)).to_be_visible()
        return self

    def fill_usuario_form(
        self,
        email: str,
        nome: str,
        role: str,
        status: str,
        senha: str = ""
    ) -> "UsuariosPage":
        """Preenche formulário de usuário."""
        self.fill_field(self.INPUT_EMAIL, email)
        self.fill_field(self.INPUT_NOME, nome)
        self.select_option(self.SELECT_ROLE, role)
        self.select_option(self.SELECT_STATUS, status)
        if senha:
            self.fill_field(self.INPUT_SENHA, senha)
        return self

    def save_usuario(self) -> "UsuariosPage":
        """Salva o formulário de usuário."""
        self.page.click(self.BTN_SALVAR)
        self.page.wait_for_load_state("networkidle")
        # Aguarda redirecionar para a lista
        self.page.wait_for_url("**/admin/usuarios**", timeout=10000)
        # Aguarda a tabela carregar
        self.page.wait_for_selector(self.TABELA_USUARIOS, state="visible", timeout=5000)
        return self

    def create_usuario(self, email: str, nome: str, role: str, status: str, senha: str) -> "UsuariosPage":
        """Fluxo completo de criação de usuário."""
        self.click_novo_usuario()
        self.fill_usuario_form(email, nome, role, status, senha)
        self.save_usuario()
        # Verifica se houve mensagem de erro
        alert_error = self.page.locator("[data-testid='alert-error']")
        if alert_error.is_visible():
            raise Exception(f"Erro ao criar usuário: {alert_error.inner_text()}")
        # Busca o usuário para garantir que aparece (pode estar em outra página devido à paginação)
        self.search(email)
        self.page.wait_for_selector(f"[data-testid='usuario-row']:has-text('{email}')", state="visible", timeout=10000)
        # Verifica se realmente foi criado
        if not self.usuario_exists(email):
            raise Exception(f"Usuário {email} não aparece na tabela após criação")
        return self

    def search(self, termo: str) -> "UsuariosPage":
        """Busca usuários."""
        self.fill_field(self.INPUT_SEARCH, termo)
        self.click_and_wait(self.BTN_SEARCH)
        return self

    def clear_search(self) -> "UsuariosPage":
        """Limpa busca."""
        self.click_and_wait(self.BTN_LIMPAR)
        return self

    def get_usuario_row(self, email: str):
        """Retorna linha da tabela para um email."""
        return self.page.locator(f"{self.USUARIO_ROW}:has-text('{email}')")

    def get_usuario_status(self, email: str) -> str:
        """Retorna status do usuário na tabela."""
        row = self.get_usuario_row(email)
        badge = row.locator(".badge-status-ativo, .badge-status-bloqueado")
        expect(badge).to_be_visible()
        return badge.inner_text().strip()

    def get_usuario_tentativas(self, email: str) -> int:
        """Retorna tentativas falhas do usuário."""
        row = self.get_usuario_row(email)
        badge = row.locator(".badge-attempts, .badge-zero")
        expect(badge).to_be_visible()
        return int(badge.inner_text().strip())

    def click_editar(self, email: str) -> "UsuariosPage":
        """Clica em editar para um usuário."""
        row = self.get_usuario_row(email)
        row.locator(self.BTN_EDITAR).click()
        self.page.wait_for_load_state("networkidle")
        expect(self.page.locator(self.USUARIO_FORM)).to_be_visible()
        return self

    def click_desbloquear(self, email: str) -> "UsuariosPage":
        """Desbloqueia um usuário via POST direto usando CSRF do formulário de edição."""
        # Busca o usuário para confirmar que existe e obter        self.search(email)
        self.page.wait_for_selector(f"[data-testid='usuario-row']:has-text('{email}')", state="visible", timeout=10000)
        row = self.get_usuario_row(email)
        expect(row).to_be_visible()

        # Extrai o ID do usuário do link de editar
        edit_link = row.locator(self.BTN_EDITAR)
        href = edit_link.get_attribute("href")
        if not href:
            raise Exception(f"Não foi possível obter link de edição para {email}")

        match = re.search(r'/admin/usuarios/(\d+)/editar', href)
        if not match:
            raise Exception(f"Não foi possível extrair ID do usuário de {href}")
        user_id = match.group(1)

        # Navega para a página de edição para obter o CSRF token
        edit_link.click()
        self.page.wait_for_load_state("networkidle")
        expect(self.page.locator(self.USUARIO_FORM)).to_be_visible()

        # Obtém o CSRF token do formulário de editar
        csrf_token = self.page.locator('input[name="_csrf"]').first.get_attribute("value")
        if not csrf_token:
            raise Exception("CSRF token não encontrado no formulário de edição")

        # Faz POST para desbloquear
        response = self.page.request.post(
            f"{self.base_url}/admin/usuarios/{user_id}/desbloquear",
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRF": csrf_token
            },
            data=f"_csrf={csrf_token}"
        )

        if not response.ok:
            raise Exception(f"Falha ao desbloquear usuário: {response.status()} - {response.text()}")
        # Volta para a lista de usuários
        self.click_voltar()
        self.page.wait_for_load_state("networkidle")
        # Busca novamente para poder verificar o status
        self.search(email)
        self.page.wait_for_selector(f"[data-testid='usuario-row']:has-text('{email}')", state="visible", timeout=10000)
        return self

    def click_voltar(self) -> "UsuariosPage":
        """Clica em voltar."""
        self.click_and_wait(self.BTN_VOLTAR)
        return self

    def is_on_usuarios_page(self) -> bool:
        """Verifica se está na página de usuários."""
        return "/admin/usuarios" in self.page.url and "/novo" not in self.page.url and "/editar" not in self.page.url

    def is_on_form_page(self) -> bool:
        """Verifica se está no formulário (novo ou editar)."""
        return self.page.locator(self.USUARIO_FORM).is_visible()

    def usuario_exists(self, email: str) -> bool:
        """Verifica se usuário existe na tabela."""
        # Busca na tabela inteira
        rows = self.page.locator(self.USUARIO_ROW)
        count = rows.count()
        for i in range(count):
            if email in rows.nth(i).inner_text():
                return True
        return False