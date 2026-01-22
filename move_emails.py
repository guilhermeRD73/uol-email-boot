from playwright.sync_api import sync_playwright

# ================= CONFIGURAÇÕES =================
URL_LOGIN = "https://email.uolhost.com.br/"

NOME_PASTA_DESTINO = "Emails_Antigos_2024"

SELETOR_CHECKBOX_TODOS = "label.check-all.checkbox-ui[ng-click='toggleSelectionAll()']"
SELETOR_BOTAO_MOVER = "span[ng-click*='onMoveToFolder']"

SELETOR_ORGANIZAR = "span.title-menu:has-text('Organizar')"
SELETOR_ANTIGOS_INICIO = "label[ng-click*=\"onOrderBy(orderTerm, 'ASC')\"]"

SELETOR_CRIAR_NOVA_PASTA = "span.fc-folder-item-text:has-text('Criar nova pasta')"
SELETOR_INPUT_NOME_PASTA = "input#filter-name"
SELETOR_BOTAO_CRIAR_PASTA = "button[ng-click*='saveNewFolder']"
# =================================================


def criar_pasta(page):
    try:
        print("📁 Abrindo tela de criação de pasta...")

        # Garante estabilidade
        page.wait_for_load_state("networkidle", timeout=15000)

        # Abre "Criar nova pasta"
        criar = page.locator(
            "span.fc-folder-item-text",
            has_text="Criar nova pasta"
        ).first

        criar.wait_for(state="visible", timeout=15000)
        criar.scroll_into_view_if_needed()
        criar.click()

        # Aguarda o input
        input_nome = page.locator("#filter-name").first
        input_nome.wait_for(state="visible", timeout=15000)

        print("✍️ Digite o nome da pasta no site")
        input("➡️ Depois pressione ENTER aqui no terminal")

        # CAPTURA O TEXTO DIGITADO
        nome_pasta = input_nome.input_value().strip()

        if not nome_pasta:
            print("🛑 Nome da pasta vazio")
            return None

        print(f"📌 Nome da pasta capturado: {nome_pasta}")

        # NÃO CLICA EM NADA
        return nome_pasta

    except Exception as e:
        print(f"❌ Erro ao capturar nome da pasta: {e}")
        return None


def selecionar_emails(page):
    try:
        checkbox = page.locator(SELETOR_CHECKBOX_TODOS).first
        checkbox.wait_for(timeout=5000)

        classe = checkbox.get_attribute("class") or ""
        if "icon-fc_check_box_pressionado2" not in classe:
            checkbox.scroll_into_view_if_needed()
            checkbox.click()
            page.wait_for_timeout(2000)

        print("✅ Emails selecionados")
        return True

    except Exception as e:
        print(f"❌ Erro ao selecionar: {e}")
        return False


def clicar_botao_mover(page):
    try:
        botao = page.locator(SELETOR_BOTAO_MOVER).first
        botao.wait_for(timeout=5000)
        botao.scroll_into_view_if_needed()

        try:
            botao.click(timeout=3000)
        except:
            page.evaluate("""
                () => {
                    const el = document.querySelector("span[ng-click*='onMoveToFolder']");
                    if (el) el.click();
                }
            """)

        print("✅ Botão Mover clicado")
        return True

    except Exception as e:
        print(f"❌ Erro ao clicar Mover: {e}")
        return False


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(URL_LOGIN)

        print("🚀 Faça login manualmente")
        print("➡️ Abra a caixa de entrada")
        print("➡️ Pressione ENTER")
        input()

        # 🔹 Criar pasta e capturar nome
        pasta_destino = criar_pasta(page)

        if not pasta_destino:
            print("🛑 Falha ao criar pasta. Encerrando.")
            browser.close()
            return

        # 🔹 Organizar: Antigos no início
        if not organizar_antigos_no_inicio(page):
            print("🛑 Falha ao organizar")
            browser.close()
            return

        # 🔹 Selecionar emails
        if not selecionar_emails(page):
            print("🛑 Falha ao selecionar")
            browser.close()
            return

        # 🔹 Clicar botão mover
        if not clicar_botao_mover(page):
            print("🛑 Falha ao mover")
            browser.close()
            return

        print("🎯 Pronto para escolher a pasta destino")
        print("➡️ Pressione ENTER para sair")
        input()

        browser.close()


if __name__ == "__main__":
    main()
