import asyncio
import json
import sys
import flet as ft
import requests

# TODO Atualizar versão do Flet no github pages


async def buscar_json_api(url: str) -> dict:
    # No navegador
    if sys.platform == "emscripten":
        from pyodide.http import pyfetch

        resp = await pyfetch(url, method="GET")
        if resp.status != 200:
            raise RuntimeError(f"Erro HTTP {resp.status}")
        texto = await resp.string()
        return json.loads(texto)

    # No PC
    def _requisicao_sync():
        resposta = requests.get(url, timeout=15)
        resposta.raise_for_status()
        return resposta.json()

    return await asyncio.to_thread(_requisicao_sync)


async def palavra_aleatoria() -> str:
    url = "https://api.dicionario-aberto.net/random"
    acentos = "áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ"
    while True:
        dados = await buscar_json_api(url)
        palavra_API = dados.get("word") or ""

        if palavra_API and not any(c in acentos for c in palavra_API):
            return palavra_API


def main(page: ft.Page):
    palavras_geradas = 0 
    page.title = "Caça Palavras"
    page.theme_mode = ft.ThemeMode.DARK
    page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.PURPLE)


        
    if not page.web:
        page.window.width = 400
        page.window.height = 600
        page.window.center()

    palavra_descobrir = ft.Text("", size=30)
    palavra_resultado = ""
    letras_digitadas = []
    letras_reveladas = []
    exibir_letras_digitadas = ft.Text(f"Letras digitadas: {', '.join(letras_digitadas)}")

    def clean_textfild_alerts():
        escreva.error_text = None
        escreva.helper_text = None
        escreva.helper_style = None

    async def atualizar_palavra(e):
        nonlocal palavra_resultado, letras_reveladas
        gerar_palavra_button.content = "⏳ Buscando..."
        gerar_palavra_button.disabled = True
        clean_textfild_alerts()
        page.update()

        try:
            nova_palavra = await palavra_aleatoria()
            palavra_resultado = nova_palavra
            letras_digitadas.clear()
            letras_reveladas = ["_" for _ in nova_palavra]
            instrucao_inicial.visible = False

            escreva.value = ""
            

            exibir_letras_digitadas.value = f"Letras digitadas: {', '.join(letras_digitadas)}"
            oculta = "".join(["_" for _ in nova_palavra])
            palavra_descobrir.value = f"{oculta}"
        except Exception as err:
            escreva.error_text = f"Erro ao buscar palavra: {err}"
        finally:
            gerar_palavra_button.content = "🔄 Gerar palavra"
            gerar_palavra_button.disabled = False
            page.update()
            await escreva.focus()

    async def tentativa(e):
        clean_textfild_alerts()

        letra = str(escreva.value).lower()

        if len(letra) != 1 or not letra.isalpha():
            escreva.error_text = "⛔Digite somente letras!"
        elif letra in letras_digitadas:
            escreva.error_text = f"❌A letra {letra} já foi digitada"
        else:
            letras_digitadas.append(letra)
            exibir_letras_digitadas.value = f"Letras digitadas: {', '.join(letras_digitadas)}"
            if letra in palavra_resultado.lower():
                escreva.helper_text = "✅Você acertou a letra"
                escreva.helper_style = ft.TextStyle(color=ft.Colors.GREEN, weight=ft.FontWeight.BOLD)
                for i, caractere in enumerate(palavra_resultado):
                    if caractere.lower() == letra:
                        letras_reveladas[i] = caractere
                palavra_descobrir.value = " ".join(letras_reveladas)
            else:
                escreva.helper_text = f"❌A letra {letra} não está na palavra secreta"
                escreva.helper_style = ft.TextStyle(color=ft.Colors.RED, weight=ft.FontWeight.BOLD)

        escreva.value = ""
        page.update()
        await escreva.focus()

    

    instrucao_inicial = ft.Text(value="Bem vindo(a)! Clique no botão Gerar palavra para começar!")


    escreva = ft.TextField(label="Digite uma letra", max_length=1, on_submit=tentativa, width=300)
    gerar_palavra_button = ft.Button(content="🔄 Gerar palavra", on_click=atualizar_palavra)

    page.add(
        ft.SafeArea(
            ft.Container(
                ft.Column(
                    [   
                        ft.Container(height=20),
                        instrucao_inicial,
                        ft.Container(height=20),
                        gerar_palavra_button,
                        ft.Container(height=40),
                        escreva,
                        exibir_letras_digitadas,
                        palavra_descobrir,
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                alignment=ft.Alignment.CENTER,
                expand=True,
            )
        )
    )


ft.run(main)