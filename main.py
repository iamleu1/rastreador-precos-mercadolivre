import requests
import pandas as pd
import os
from datetime import datetime
import time
from ferramentas import conf_sopa, pegar_titulo, pegar_valor, enviar_telegram, minerar_links

meus_alertas = {
    # Palavra-chave do produto : preço máximo desejado   
    "PlayStation 5": 40000
}

ultimos_precos_enviados = {}

while True:
    print("=== MONITOR DE PREÇOS INICIADO ===")
    print(f"\nIniciando nova rodada de monitoramento: {datetime.now().strftime('%H:%M:%S')}")
    urls = [
        #"https://lista.mercadolivre.com.br/playstation-5"
]

    for url_da_pagina_de_busca in urls:
        try:

            lista_de_links = minerar_links(url_da_pagina_de_busca)

            if not lista_de_links:
                print("O site não devolveu links. Esperando 30s para não ser bloqueado...")
                time.sleep(30)
                continue

            for url_da_pagina_do_produto in lista_de_links:
                status = 'Indefinido'
                economia = 0
                print(f"\nVerificando produto: {url_da_pagina_do_produto}")

                sopa_do_produto = conf_sopa(url_da_pagina_do_produto)
                if not sopa_do_produto:
                    time.sleep(5)
                    continue
                titulo = pegar_titulo(sopa_do_produto)
                valor = pegar_valor(sopa_do_produto)
                data_now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

                if valor and valor != "0":
                    print(f"Valor real encontrado: R$ {valor}")
                    valor_num = float(valor.replace(',', '.'))
                    status = "Normal"
                

                    for nome_alerta, preco_limite in meus_alertas.items():
                            if nome_alerta.lower() in titulo.lower() and valor_num <= preco_limite:

                                ultimo_aviso = ultimos_precos_enviados.get(nome_alerta, float('inf'))
                                if valor_num < ultimo_aviso:    

                                    print(f"ACHOU! {titulo} está por R$ {valor_num} (Limite: R$ {preco_limite}) {url_da_pagina_do_produto}")
                                    economia = round(preco_limite - valor_num, 2)                                    
                                    status = "ACHOU! este valor está barato!"
                                    msg = f"{titulo[:40]}... \npor R$ {valor_num}!"
                                    link = url_da_pagina_do_produto
                                    enviar_telegram(msg, link)
                                    ultimos_precos_enviados[nome_alerta] = valor_num

                                else:
                                    print(f"Produto {titulo} encontrado por R$ {valor_num}, mas já foi avisado.") 
                else: 
                    print("Não foi possível obter o valor corretamente.")
                dados = {
                        'Produto': [titulo],
                        'Preço': [str(valor).replace('.', ',')],
                        'Status': [status],
                        'Economia (R$)':[economia],
                        'Data e Hora': [data_now],
                        'Link': [url_da_pagina_do_produto]
                        }
                df = pd.DataFrame(dados)
                df.to_csv('precos.csv', mode='a', index=False, header=not os.path.exists('precos.csv'))
            time.sleep(10)

        except Exception as e:
            print(f"Erro ao processar o produto: {e}")
    agora = datetime.now().strftime('%H:%M:%S')
    print(f"\nRodada finalizada. Esperando 30 minutos para a próxima... {agora}")
    time.sleep(1800)
            