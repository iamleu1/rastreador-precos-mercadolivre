import requests
import random
from bs4 import BeautifulSoup
from urllib.parse import quote

def conf_sopa(url):
    #aqui é onde vamos "enganar" o mercado livre para não bloquear o robô. Esses "agentes" vão simular acessos de navegadores aleatórios,
    agentes = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    ]
    

    origens = [
        #as "origens" vão simular que o acesso veio de uma pesquisa no Google ou Bing ou  por exemplo duckduckgo. Isso ajuda a evitar bloqueios e a manter o robô funcionando por mais tempo.
        "https://www.google.com.br/",
        "https://www.bing.com/",
        "https://duckduckgo.com/",
        "https://www.google.com/",
        "https://www.google.com.br/search?q=mercadolivre"
    ]
    
    headers = {
         #usamos os agentes e o origens para criar um cabeçalho de requisição, que vai sortear um agente e uma origem para o mercado livre pesar que é um humano acessando o site.
        "User-Agent": random.choice(agentes),
        "Referer": random.choice(origens), 
        "Accept-Language": "pt-BR,pt;q=0.9", #fala para o site que nós falamos português
        "Cache-Control": "max-age=0" , #solicita a "versão mais recente" do site, não a versão em cache
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }
    
    try:                                         #se demorar mais de 15 segundos para abrir, ele desiste
        resposta = requests.get(url, headers=headers, timeout=15)
        
        if resposta.status_code == 403:
            print("Erro 403: O site barrou o robô. Tente reiniciar a internet.")
            return None
            
        return BeautifulSoup(resposta.text, 'html.parser')
    except Exception as e:
        print(f"Erro de conexão: {e}")
        return None

def minerar_links(url):
    sopa = conf_sopa(url)
    if not sopa: return []
    
    links_limpos = []

    for tag in sopa.find_all("a", href=True):
        link = tag['href']
        if "/p/MLB" in link or "/MLB-" in link:

            link_curto = link.split("#")[0].split("?")[0]
            if link_curto not in links_limpos:
                links_limpos.append(link_curto)
    
    if len(links_limpos) > 0:

        print(f"Sucesso! Encontrei {len(links_limpos[:7])} produtos.")
        return links_limpos[:7]
    else:
        print("O site não mostrou links. O IP pode estar marcado.")
        return []

def pegar_titulo(sopa_pronta):

    tag = sopa_pronta.find("h1", class_="ui-pdp-title")
    if not tag:
        tag = sopa_pronta.find("h3", class_="poly-component__title-wrapper")
    return tag.text.strip() if tag else "Produto Desconhecido"

def pegar_valor(sopa_pronta):

    tag = sopa_pronta.find("meta", itemprop="price")
    return tag["content"] if tag else "0"

def enviar_telegram(mensagem, link):
    token = "#SEU TOKEN DO TELEGRAM AQUI"
    chat_id = "#SEU CHAT ID AQUI"
    
    texto = (
        f"<b>ACHOU!</b>\n"
        f"{mensagem}\n"
        f"<a href='{link}'>Ver no Mercado Livre</a>"
    )
    
    url_final = f"https://api.telegram.org/bot{token}/sendMessage?chat_id={chat_id}&text={quote(texto)}&parse_mode=HTML"
    
    try:
        requests.get(url_final)
        print("Notificação enviada para o Telegram!")
    except:
        print("Erro ao enviar para o Telegram.")