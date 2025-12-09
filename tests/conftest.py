"""
Pytest конфигурация и глобальные фиксчуры для всех тестов.
"""
import os
import sys
import pytest
from pathlib import Path

# Добавляем корневую директорию проекта в sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app import app as flask_app


@pytest.fixture(scope='session')
def app():
    """Фиксчура для Flask приложения."""
    flask_app.config['TESTING'] = True
    return flask_app


@pytest.fixture
def client(app):
    """Фиксчура для тестирования HTTP запросов к приложению."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Фиксчура для CLI команд Flask приложения."""
    return app.test_cli_runner()


@pytest.fixture
def selenium_driver():
    """Фиксчура для Selenium WebDriver (Chrome)."""
    pytest.importorskip('selenium')
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless')  # Раскомментируйте для headless режима
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    yield driver
    driver.quit()


@pytest.fixture
def firefox_driver():
    """Фиксчура для Selenium WebDriver (Firefox)."""
    pytest.importorskip('selenium')
    from selenium import webdriver
    from selenium.webdriver.firefox.service import Service
    from webdriver_manager.firefox import GeckoDriverManager
    
    options = webdriver.FirefoxOptions()
    # options.add_argument('--headless')
    
    driver = webdriver.Firefox(service=Service(GeckoDriverManager().install()), options=options)
    yield driver
    driver.quit()


@pytest.fixture
def api_key():
    """Фиксчура для получения API ключа из окружения."""
    from dotenv import load_dotenv
    load_dotenv()
    key = os.getenv('MENTORPIECE_API_KEY')
    return key


@pytest.fixture
def sample_text():
    """Фиксчура с образцом текста для тестирования перевода."""
    return "Hello, this is a test text for translation."


@pytest.fixture
def valid_languages():
    """Фиксчура со списком поддерживаемых языков."""
    return ['English', 'French', 'German']
