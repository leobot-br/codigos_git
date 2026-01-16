
import openpyxl
from requests import options
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import openpyxl
from urllib.parse import urlparse, parse_qs
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import re
import logging
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import Select
import undetected_chromedriver as uc
import os

def acao(tempo, atributo,valor_atributo, acao, write = None , numero_elemento = 0,delay = 0.1):
    global driver
    max_tentativas = int(tempo/delay)
    tentativa = 0
    delay_inicial = 0.6
    time.sleep(delay_inicial)
    while tentativa <= max_tentativas:
        try:
            element = driver.find_elements(atributo, valor_atributo)                   
            if acao == 'click':
                element[numero_elemento].click()
                break
            elif acao == 'clear':
                element[numero_elemento].clear()
                break
            elif acao == 'move':
                ActionChains(driver).move_to_element(element[numero_elemento]).perform()
                break
            elif acao == 'write':
                try:
                    element[numero_elemento].clear()
                except:
                    pass
                element[numero_elemento].send_keys(write)
                break
            elif acao == 'localizar':
                if len(element)>0:
                    break
                else:
                    raise erro(f'elemento {valor_atributo} nao localizado')
            elif acao == 'valor':
                return element[numero_elemento].text    
            else:
                return element[numero_elemento].get_attribute(acao)                          

        except Exception as e:
            if tentativa == max_tentativas:
                raise Exception(f'erro ao interagir com elemento de atributo {atributo} com valor {valor_atributo}: {e}')
            time.sleep(delay)
            tentativa = tentativa + 1

def init_driver(service, options):
    global driver
    #driver = uc.Chrome(service=service, options=options)
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def abrir_navegador(pasta_download, preco_minimo, preco_maximo): # FUNÇÃO PARA ABRIR O NAVEGADOR
    #global lista_imagens
    lista_imagens = []
    log_erros = []
    log = []
    
    pasta_padrao_download = pasta_download
    caminho_para_chromedriver = f"C:\\Users\\leona\\OneDrive\\Área de Trabalho\\dowloads_conferencias\\chromedriver-win64\\chromedriver-win64\\chromedriver.exe"

    chrome_driver_path = caminho_para_chromedriver
    service = Service(chrome_driver_path)

    chrome_options = Options()
    chrome_options.add_experimental_option("prefs", {
        "download.default_directory": pasta_padrao_download
    })

    link = f'https://www.chavesnamao.com.br/imoveis-a-venda/pr-pontal-do-parana/?filtro=pmin:{preco_minimo},pmax:{preco_maximo}' ### DEFINIR O LINK A SER ABERTO ### 

    global driver
    driver = init_driver(service, chrome_options)
    driver.maximize_window()
    driver.get(link) 
    time.sleep(5)
    
    

    
def collect_links_by_scrolling(driver, xpath='//div[@data-template="list"]//a', pixels=1000, steps=3, wait=1.0, max_no_new=15, max_scrolls=None):
    """
    Rola a página e coleta hrefs encontrados pelo xpath até não aparecerem novos links por max_no_new iterações
    ou até max_scrolls (se fornecido).
    Retorna lista ordenada de links.
    """
    import time
    collected = []
    collected_set = set()
    no_new = 0
    scrolls = 0

    while True:
        # faz o scroll
        try:
            scroll_down(pixels=pixels, steps=steps, wait=wait, driver=driver)
        except Exception:
            driver.execute_script("window.scrollBy(0, arguments[0]);", int(pixels))
            time.sleep(wait)

        time.sleep(wait)  # aguarda carregamento

        # coleta hrefs, ignorando elementos stale
        hrefs = set()  # usa set para deduplicação rápida
        elems = driver.find_elements(By.XPATH, xpath)
        for e in elems:
            try:
                h = e.get_attribute('href')
                if h and h not in hrefs:
                    hrefs.add(h)
            except Exception:
                continue  # ignora stale ou outros erros
        hrefs = list(hrefs)  # ignora stale ou outros erros
        new = 0
        for h in hrefs:
            if h not in collected_set:
                collected_set.add(h)
                collected.append(h)
                new += 1
                print(f'link adicionado: {h}')

        if new == 0:
            no_new += 1
            print(f'Nenhum link novo (consecutivo: {no_new})')
        else:
            no_new = 0

        scrolls += 1
        print(f'Links: {len(collected)} (scrolls: {scrolls})')

        if max_scrolls is not None and scrolls >= int(max_scrolls):
            break
        if max_no_new is not None and no_new >= int(max_no_new):
            print('Sem novos links por várias iterações — parando.')            
            driver.quit()
            num = num +1 
            if num < 6:  # assumindo 6 faixas
                abrir_navegador(f'C:\Smartbot\0_Smartbot_Leo\Leo\download_padrao\imoveis', faixa = num)
                collect_links_by_scrolling(
                    driver,
                    xpath='//div[@data-template="list"]//a',
                    pixels=1000,
                    steps=3,
                    wait=1.0,
                    max_no_new=15,
                    max_scrolls=200
                )
                
    return collected

# Exemplo de uso, substituindo seu loop atual:

# Salvar
# import pandas as pd
# pd.DataFrame(lista_links, columns=['Links']).to_excel('links_extraidos.xlsx', index=False)
# # ...existing code...
def substitui_imovel(texto):
    if texto == "Terreno / Lote" or texto == "Terreno comercial" or texto == "Terreno em Condomínio":
        return "terreno"
    
    if texto == "Casa / Sobrado" or texto == "Casa em Condomínio" or texto == "Casa / Sobrado em Condomínio" or texto == "Kitnet / Stúdio":
        return "casa"  
    
    if texto == "Apartamento" or texto == "Cobertura" or texto == "Loft" or texto == "Prédio" or texto == "Kitnet / Studio" or texto == "Flat":
        return "apartamento"

    if texto == "Casa / Sobrado Comercial" or texto == "Conj. Comercial / Sala" or texto == "Loja / Comércio":
        return "sala_comercial"
    
    if texto == "Sítio / Chácara" or texto == "Fazenda":
        return "chacara"

    if texto == "Galpão / Depósito" or texto == "Garagem": 
        return "galpao"

def encontra_lat_lon(mapa):
    parsed = urlparse(mapa)
    params = parse_qs(parsed.query)
    ll = params.get('ll', [''])[0]

    if ll:
        lat, lon = ll.split(',')[0:2]
        return lat, lon
    else:
        return None, None

def separa_endereco(endereco):
    logradouro = ""
    numero = 0
    bairro = ""
    cidade_uf = ""
    if endereco == "Endereço Indisponível":
        return logradouro, numero, bairro, cidade_uf

    # Tenta: logradouro, numero, bairro, cidade/UF
    padrao1 = r"^(.*?),\s*(\d+),\s*(.*?),\s*([^,]+\/[A-Z]{2})$"
    # Tenta: logradouro, bairro, cidade/UF (sem número)
    padrao2 = r"^(.*?),\s*(.*?),\s*([^,]+\/[A-Z]{2})$"

    match = re.match(padrao1, endereco.strip())
    if match:
        logradouro = match.group(1).strip()
        numero = int(match.group(2))
        bairro = match.group(3).strip()
        cidade_uf = match.group(4).strip()
    else:
        match = re.match(padrao2, endereco.strip())
        if match:
            logradouro = match.group(1).strip()
            numero = 0
            bairro = match.group(2).strip()
            cidade_uf = match.group(3).strip()
    return logradouro, numero, bairro, cidade_uf



options = Options()
#options.add_argument("--headless=new")        # ← navegador oculto
options.add_argument("--start-maximized")     # ← inicia maximizado
options.add_argument("--disable-gpu")         # ← melhora estabilidade
options.add_argument("--window-size=1920,1080")  # ← simula tela cheia
options.add_argument("--no-sandbox")          # ← evita erros em alguns sistemas  


# Inicia o driver (supondo que já configurou o options corretamente)
# Crie uma lista para armazenar todos os imóveis
def processa_imovel(molecula):
    try:
        driver = webdriver.Chrome(options=options)
        driver.get(molecula)
        time.sleep(1)
        # ... scraping dos dados ...
        try:
            tipo = driver.find_element(By.XPATH, '//span[@class="row spacing style_realtyType__TTt5s"]').text
            tipo = substitui_imovel(tipo)
        except:
            tipo = None
        # ... repita para os outros campos ...
        try:
            valor_imovel = driver.find_element(By.XPATH, '//span[@class="style_clamp__m7txb"]').text
        except:
            valor_imovel = None

        try:
            area_total = driver.find_element(By.XPATH, "//p[@aria-label='area-total']//b").text
        except:
            area_total = None

        try:
            area_util = driver.find_element(By.XPATH, "//p[@aria-label='area-util']//b").text
        except:
            area_util = None

        try:
            quartos = driver.find_element(By.XPATH, "//p[@aria-label='Quartos']//b").text
        except:
            quartos = None

        try:
            suites = driver.find_element(By.XPATH, "//p[@aria-label='Suites']//b").text
        except:
            suites = None

        try:
            banheiros = driver.find_element(By.XPATH, "//p[@aria-label='Banheiros']//b").text
        except:
            banheiros = None

        try:
            garagens = driver.find_element(By.XPATH, "//p[@aria-label='Garagens']//b").text
        except:
            garagens = None

        try:
            endereco = driver.find_element(By.XPATH, '//span[@class="row spacing-1x"]').text
            logradouro, numero, bairro, cidade_uf = separa_endereco(endereco) 
        except:
            endereco = None
        try:
            descricao = driver.find_element('xpath', "//div[@class='column spacing-1x undefined']").text
        except:
            descricao = "errou"
            
        entidade = "PM-PONTALDOPARANA"
        try:
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "tablink-map"))).click()
            iframe = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//iframe[starts-with(@src, 'https://www.google.com/maps/embed')]"))
            )
            driver.switch_to.frame(iframe)
            maps_link = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@class='google-maps-link']//a[@aria-label='Ver mapa ampliado']"))
            ).get_attribute("href")
            latitude, longitude = encontra_lat_lon(maps_link)
            driver.switch_to.default_content()
        except Exception as e:
            logging.warning(f"Imóvel sem mapa: {molecula} - {e}")
            latitude, longitude = None, None
        return [tipo, endereco, logradouro, numero, bairro, area_util, area_total, valor_imovel, quartos, banheiros, molecula, latitude, longitude, descricao, entidade]
    except Exception as e:
        logging.error(f"Erro no imóvel {molecula}: {e}")
        return None
    finally:
        driver.quit()
#execução principal do codigo de extracao de links
faixas_preco = [
    (10000, 250000),
    (250000, 400000),
    (400000, 500000),
    (500000, 650000),
    (650000, 800000),
    (800000, 1300000),
    (1300000, ""),
    # Adicione mais faixas conforme necessário
]

lista_links = []

for faixa in faixas_preco:
    preco_minimo = faixa[0]
    preco_maximo = faixa[1]
    abrir_navegador(f'C:\Smartbot\0_Smartbot_Leo\Leo\download_padrao\imoveis', preco_minimo, preco_maximo)
    print(f'Coletando links para faixa de preço: {preco_minimo} a {preco_maximo}')
    links = collect_links_by_scrolling(
        driver,
        xpath='//div[@data-template="list"]//a',
        pixels=1000,
        steps=3,
        wait=0.7,
        max_no_new=15,
        max_scrolls=2
    )
    lista_links.extend(links)
    driver.quit()
    time.sleep(2)  # Pausa entre faixas de preço

pd.DataFrame(lista_links, columns=['Links']).to_excel('links_extraidos_chavesnamao_final.xlsx', index=False)


options = Options()
#options.add_argument("--headless=new")        # ← navegador oculto
options.add_argument("--start-maximized")     # ← inicia maximizado
options.add_argument("--disable-gpu")         # ← melhora estabilidade
options.add_argument("--window-size=1920,1080")  # ← simula tela cheia
options.add_argument("--no-sandbox")          # ← evita erros em alguns sistemas  
logradouro = ""
numero = 0
bairro = ""
cidade_uf = ""
atrabalho = openpyxl.load_workbook("links_extraidos_chavesnamao_final.xlsx")
planilha = atrabalho.active

todos_imoveis = []
i = 0
with ThreadPoolExecutor(max_workers=1) as executor:
    futures = [executor.submit(processa_imovel, planilha.cell(row=linha, column=1).value) 
               for linha in range(2, planilha.max_row + 1) 
               if planilha.cell(row=linha, column=1).value]
    for future in as_completed(futures):
        try:
            resultado = future.result()
            if resultado:
                todos_imoveis.append(resultado)
                print(f"imovel {i} processado: {resultado[10]}")
                i += 1
        except Exception as e:
            print(f"Erro em future: {e}")

# Salvar todos os imóveis no Excel
colunas = ["tipo_imovel", "endereco", "rua_avenida", "numero", "bairro_zona", "metragem", "metragem_total", "valor", "quartos", "banheiros", "link", "latitude", "longitude", "descricao_imovel", "entidade"]
df = pd.DataFrame(todos_imoveis, columns=colunas)
df.to_excel("dados_extraidos.xlsx", index=False)
print("Extração concluída e salva em dados_extraidos.xlsx")