import requests
import time
import re
import unicodedata

TOKEN = "7758982624:AAEBM8k_-cNlmLziLbbzfw80mFYU0kZD2Wc"

cidade_responsavel = {
    "Itajai": ["@Andrei_Valerievich", "@sokolov_br"],
    "Torres": ["@Omarov_tut", "@Lorenzo_Albornoz_GE_BRRS"],
    "Gramado": ["@Omarov_tut", "@Lorenzo_Albornoz_GE_BRRS"],
    "Blumenau": ["@Andrei_Valerievich", "@sokolov_br"],
    "Brasilia": ["@Yawik"],
    "Londrina": ["@Omarov_tut", "@Wellington_Christian_BRPR"],
    "Matinhos": ["@Omarov_tut", "@Wellington_Christian_BRPR"],
    "Palhoça": ["@Andrei_Valerievich", "@Evgenii_Grishin_JET"],
    "Guaratuba": ["@Omarov_tut", "@Wellington_Christian_BRPR"],
    "Joinville": ["@Andrei_Valerievich", "@sokolov_br"],
    "Tramandai": ["@Omarov_tut", "@Lorenzo_Albornoz_GE_BRRS"],
    "Navegantes": ["@Andrei_Valerievich", "@sokolov_br"],
    "Porto Alegre": ["@Omarov_tut", "@Lorenzo_Albornoz_GE_BRRS"],
    "Florianopolis": ["@Andrei_Valerievich", "@Evgenii_Grishin_JET"],
    "Florianopolis (Campeche)": ["@Andrei_Valerievich", "@Evgenii_Grishin_JET"],
    "Florianopolis (Ingleses)": ["@Andrei_Valerievich", "@Evgenii_Grishin_JET"],
    "Novo Hamburgo": ["@Omarov_tut", "@Giovanni_Ibing_GE_BRRS"],
    "Capão de Canoa": ["@Omarov_tut", "@Lorenzo_Albornoz_GE_BRRS"],
    "Balneario-Camboriu": ["@Andrei_Valerievich", "@sokolov_br"]
}

# 🔤 remove acentos e padroniza
def normalizar(texto):
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    ).lower()

def enviar_mensagem(chat_id, texto):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": chat_id, "text": texto})

def processar_texto(texto):
    alertas = []
    linhas = texto.split("\n")

    cidade_atual = None

    for linha in linhas:
        linha = linha.strip()

        # 📍 identifica cidade
        if linha.startswith("📍"):
            cidade_atual = linha.replace("📍", "").strip()

        # 📊 identifica porcentagem
        elif "To monitors" in linha and cidade_atual:
            match = re.search(r"(\d+)%", linha)

            if match:
                valor = int(match.group(1))

                if valor < 90:
                    cidade_norm = normalizar(cidade_atual)

                    for cidade_dict, gestores in cidade_responsavel.items():
                        if normalizar(cidade_dict) == cidade_norm:
                            gestores_texto = " ".join(gestores)
                            alerta = f"📉 {cidade_atual} — {valor}%\n{gestores_texto}"
                            alertas.append(alerta)
                            break

    if alertas:
        return "⚠️ Cidades abaixo de 90%:\n\n" + "\n\n".join(alertas)
    else:
        return None

def rodar_bot():
    ultimo_update_id = None

    while True:
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

        if ultimo_update_id is not None:
            url += f"?offset={ultimo_update_id + 1}"

        response = requests.get(url).json()

        for update in response["result"]:
            ultimo_update_id = update["update_id"]

            if "message" in update:
                chat_id = update["message"]["chat"]["id"]
                texto = update["message"].get("text", "")

                if texto == "/start":
                    enviar_mensagem(
                        chat_id,
                        "Bot ativo 🚀\n\nCole o relatório de desempenho aqui."
                    )
                else:
                    resposta = processar_texto(texto)

                    if resposta:
                        enviar_mensagem(chat_id, resposta)

        time.sleep(5)

rodar_bot()