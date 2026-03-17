import requests
import time
import re

TOKEN = "7758982624:AAEE8Vr5-YfYSVz-fPbUln9wQmOy1rin5SQ"

LIMITE = 95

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

def enviar_mensagem(chat_id, texto):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": chat_id, "text": texto})

def processar_texto(texto):
    cidades_abaixo = []
    gestores_set = set()

    # 🔥 PEGA BLOCOS COMPLETOS DE CADA CIDADE
    blocos = re.findall(r"📍\s*(.*?)\n(.*?)(?=\n📍|\Z)", texto, re.DOTALL)

    for cidade, bloco in blocos:
        cidade = cidade.strip()

        if cidade in cidade_responsavel:
            match = re.search(r"(\d+)%", bloco)

            if match:
                valor = int(match.group(1))

                if valor < LIMITE:
                    cidades_abaixo.append((cidade, valor))
                    gestores_set.update(cidade_responsavel[cidade])

    if not cidades_abaixo:
        return None

    cidades_abaixo.sort(key=lambda x: x[1])

    cidades_texto = "\n".join([f"📍 {cidade} — {valor}%" for cidade, valor in cidades_abaixo])
    gestores_texto = " ".join(sorted(gestores_set))

    mensagem = f"""🚨 Alerta crítico de desempenho (<{LIMITE}%)

As cidades abaixo estão operando fora do nível esperado:

{cidades_texto}

👥 Responsáveis:
{gestores_texto}

❗ É obrigatório retorno imediato com:
• Causa do desvio  
• Ação corretiva em andamento  
• Prazo exato de normalização  

⏱️ Prioridade máxima.
"""

    return mensagem

def rodar_bot():
    ultimo_update_id = None

    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

            if ultimo_update_id is not None:
                url += f"?offset={ultimo_update_id + 1}"

            r = requests.get(url).json()

            for update in r.get("result", []):
                ultimo_update_id = update["update_id"]

                if "message" in update:
                    chat_id = update["message"]["chat"]["id"]
                    texto = update["message"].get("text", "")

                    resposta = processar_texto(texto)

                    if resposta:
                        enviar_mensagem(chat_id, resposta)

            time.sleep(5)

        except Exception as e:
            print("ERRO:", e)
            time.sleep(5)

if __name__ == "__main__":
    rodar_bot()
