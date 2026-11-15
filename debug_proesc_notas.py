import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def debug_notas_proesc():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=options)
    try:
        url_alvo = "https://app.proesc.com/aluno/detalhamento_notas#"
        driver.get(url_alvo)
        
        print(f"[DEBUG] Acessando URL alvo: {url_alvo}")
        time.sleep(3)
        
        print(f"[DEBUG] URL atual: {driver.current_url}")
        print(f"[DEBUG] Título da página: {driver.title}")
        
        # Captura de elementos de notas para inspeção direta
        elementos = driver.find_elements(By.TAG_NAME, "tr")
        print(f"[DEBUG] Total de linhas (tr) encontradas: {len(elementos)}")
        
        for idx, elem in enumerate(elementos[:10]):
            print(f"[DEBUG_TR_{idx}]: {elem.text}")
            
    except Exception as e:
        print(f"[ERRO_DEBUG] Falha na execução direta: {str(e)}")
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_notas_proesc()
