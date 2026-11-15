import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def executar_pipeline():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=options)
    try:
        driver.get("https://www.proesc.com/login")
        wait = WebDriverWait(driver, 10)
        usuario_input = wait.until(EC.presence_of_element_located((By.ID, "username")))
        senha_input = driver.find_element(By.ID, "password")
        
        usuario_input.send_keys("seu_usuario_aqui")
        senha_input.send_keys("sua_senha_aqui")
        
        driver.find_element(By.XPATH, "//button[@type='submit']").click()
        wait.until(EC.url_changes("https://www.proesc.com/login"))
        print("Pipeline executado com sucesso no ambiente Termux.")
    except Exception as e:
        print(f"Erro no pipeline: {str(e)}")
    finally:
        driver.quit()

if __name__ == "__main__":
    executar_pipeline()
