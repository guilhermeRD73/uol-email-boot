from playwright.sync_api import sync_playwright
import tkinter as tk
from tkinter import simpledialog, messagebox
import threading

URL_LOGIN = "https://email.uolhost.com.br/"

SELETOR_CHECKBOX_TODOS = "label.check-all.checkbox-ui[ng-click='toggleSelectionAll()']"
SELETOR_BOTAO_MOVER = "span[ng-click*='onMoveToFolder']"
SELETOR_LINHA_EMAIL = "tr[ng-repeat*='message in']"
SELETOR_CHECKBOX_EMAIL = "label.checkbox-ui"

SELETOR_ORGANIZAR = "span.title-menu:has-text('Organizar')"
SELETOR_ANTIGOS_INICIO = "label[ng-click*=\"onOrderBy(orderTerm, 'ASC')\"]"

# ---------------- CONTROLE ----------------
PARAR_PROCESSO = False


# ---------------- POPUPS ----------------

def popup_nome_pasta():
    root = tk.Tk()
    root.withdraw()
    nome = simpledialog.askstring(
        "Mover emails",
        "Nome da pasta destino:"
    )
    root.destroy()
    return nome


def aguardar_login():
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo(
        "Login necessário",
        "Faça login no Webmail UOL,\n"
        "abra a Caixa de Entrada\n"
        "e clique em OK para continuar."
    )
    root.destroy()


def popup_parar():
    global PARAR_PROCESSO

    root = tk.Tk()
    root.title("Controle do Processo")
    root.geometry("300x140")
    root.resizable(False, False)

    tk.Label(
        root,
        text="Movendo emails...\nClique abaixo para parar",
        pady=10
    ).pack()

    def parar():
        global PARAR_PROCESSO
        PARAR_PROCESSO = True
        root.destroy()

    tk.Button(
        root,
        text="PARAR PROCESSO",
        bg="red",
        fg="white",
        font=("Arial", 10, "bold"),
        command=parar
    ).pack(pady=10)

    root.mainloop()


# ---------------- FUNÇÕES ----------------

def organizar_antigos_no_inicio(page):
    page.wait_for_selector(SELETOR_ORGANIZAR, timeout=120000)
    page.locator(SELETOR_ORGANIZAR).first.click()

    page.wait_for_selector(SELETOR_ANTIGOS_INICIO, timeout=10000)
    page.locator(SELETOR_ANTIGOS_INICIO).first.click()

    page.wait_for_timeout(3000)


def selecionar_100(page):
    linhas = page.locator(SELETOR_LINHA_EMAIL).all()

    for i, linha in enumerate(linhas):
        checkbox = linha.locator(SELETOR_CHECKBOX_EMAIL).first
        checkbox.scroll_into_view_if_needed()
        classe = checkbox.get_attribute("class") or ""

        if i < 100 and "pressionado" not in classe:
            checkbox.click()
        elif i >= 100 and "pressionado" in classe:
            checkbox.click()

    page.wait_for_timeout(1000)


def clicar_mover(page):
    page.locator(SELETOR_BOTAO_MOVER).first.click()
    page.wait_for_timeout(800)


def mover_para_pasta(page, nome):
    qtd_emails = page.evaluate("""
        () => {
            const entrada = document.querySelector(
                "li[ng-repeat*='INBOX'] span.fc-folder-item-text + span"
            );
            if (!entrada) return null;
            return parseInt(entrada.innerText.trim(), 10);
        }
    """)

    if qtd_emails is not None and qtd_emails <= 200:
        print(f"⏸ Parando automaticamente: restam {qtd_emails} emails")
        return False

    page.wait_for_selector(
        "span[ng-click^='moveToFolder']",
        timeout=10000
    )

    pasta = page.locator(
        "span[ng-click^='moveToFolder']",
        has_text=nome
    ).first

    pasta.scroll_into_view_if_needed()
    pasta.click()

    page.wait_for_timeout(4000)
    return True


# ---------------- MAIN ----------------

def main():
    global PARAR_PROCESSO

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(URL_LOGIN)

        aguardar_login()
        organizar_antigos_no_inicio(page)

        pasta = popup_nome_pasta()
        if not pasta:
            print("Nenhuma pasta informada. Encerrando.")
            return

        # 🔴 Abre o popup de PARAR em paralelo
        threading.Thread(target=popup_parar, daemon=True).start()

        while True:
            if PARAR_PROCESSO:
                print("🛑 Processo interrompido pelo usuário.")
                break

            page.locator(SELETOR_CHECKBOX_TODOS).first.click()
            page.wait_for_timeout(1500)

            selecionar_100(page)
            clicar_mover(page)

            if not mover_para_pasta(page, pasta):
                print("Processo finalizado com sucesso.")
                break

            if PARAR_PROCESSO:
                print("🛑 Processo interrompido pelo usuário.")
                break

            page.wait_for_timeout(5000)


if __name__ == "__main__":
    main()
