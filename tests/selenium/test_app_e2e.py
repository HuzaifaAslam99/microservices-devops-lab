import os
from selenium.webdriver.common.by import By

APP_URL = os.getenv("APP_URL", "http://localhost:5000")


def test_homepage_loads(driver):
    driver.get(APP_URL)
    assert "Microservices DevOps Lab" in driver.title
    assert driver.find_element(By.ID, "status").text == "System operational"
