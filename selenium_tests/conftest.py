import pytest
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", default=False,
                     help="Run tests in headless mode")
    parser.addoption("--browser", action="store", default="chrome",
                     help="Browser to use: chrome or firefox")


@pytest.fixture(scope="session")
def headless(request):
    return request.config.getoption("--headless")


@pytest.fixture(scope="function")
def driver(headless):
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(5)

    yield driver

    driver.quit()


@pytest.fixture
def logged_in_driver(driver):
    """Driver with standard_user already logged in."""
    from selenium_tests.pages import LoginPage
    login = LoginPage(driver)
    login.open()
    login.login("standard_user", "secret_sauce")
    return driver
