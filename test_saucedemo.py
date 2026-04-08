import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL       = "https://www.saucedemo.com"
VALID_USER     = "standard_user"
VALID_PASSWORD = "secret_sauce"


@pytest.fixture()
def driver():
    options = Options()

    options.add_experimental_option("prefs", {
        "credentials_enable_service":              False,
        "profile.password_manager_enabled":        False,
        "profile.password_manager_leak_detection": False,
        "autofill.profile_enabled":                False,
    })
    options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    options.add_argument("--disable-save-password-bubble")
    options.add_argument("--disable-features=PasswordCheck,PasswordManager")

    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(3)
    yield browser
    browser.quit()


# Scenario 1 - Login

def test_login_valid_user_redirects_to_inventory(driver):
    driver.get(BASE_URL)
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.ID, "user-name")))
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    assert "/inventory.html" in driver.current_url


def test_login_wrong_password_shows_error(driver):
    driver.get(BASE_URL)
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.ID, "user-name")))
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys("wrong_password")
    driver.find_element(By.ID, "login-button").click()
    error = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )
    assert "Username and password do not match" in error.text


# Scenario 2 - Catalogue

def test_catalogue_shows_six_products(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    products = driver.find_elements(By.CLASS_NAME, "inventory_item")
    assert len(products) == 6


def test_catalogue_sort_price_low_to_high(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    sort = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "product_sort_container"))
    )
    sort.click()
    driver.find_element(By.CSS_SELECTOR, "option[value='lohi']").click()
    WebDriverWait(driver, 10).until(
        lambda d: d.find_element(By.CLASS_NAME, "product_sort_container")
                   .get_attribute("value") == "lohi"
    )
    prices = [
        float(el.text.replace("$", ""))
        for el in driver.find_elements(By.CLASS_NAME, "inventory_item_price")
    ]
    assert prices == sorted(prices)


# Scenario 3 - Cart

def test_cart_add_one_product_badge_equals_one(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()
    badge = driver.find_element(By.CLASS_NAME, "shopping_cart_badge")
    assert int(badge.text) == 1


def test_cart_add_two_remove_one_badge_equals_one(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()
    driver.find_element(By.ID, "add-to-cart-sauce-labs-bike-light").click()
    assert int(driver.find_element(By.CLASS_NAME, "shopping_cart_badge").text) == 2
    driver.find_element(By.ID, "remove-sauce-labs-backpack").click()
    assert int(driver.find_element(By.CLASS_NAME, "shopping_cart_badge").text) == 1


# Scenario 4 - Checkout

def test_checkout_valid_data_reaches_confirmation(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/cart.html"))
    driver.find_element(By.ID, "checkout").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/checkout-step-one.html"))
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.ID, "first-name"))).send_keys("Test")
    driver.find_element(By.ID, "last-name").send_keys("User")
    driver.find_element(By.ID, "postal-code").send_keys("1000")
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "continue"))).click()
    WebDriverWait(driver, 10).until(EC.url_contains("/checkout-step-two.html"))
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "finish"))).click()
    header = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CLASS_NAME, "complete-header"))
    )
    assert header.text.strip() == "Thank you for your order!"


# Scenario 5 - Logout

def test_logout_returns_to_login_page(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    driver.find_element(By.ID, "react-burger-menu-btn").click()
    logout_link = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.ID, "logout_sidebar_link"))
    )
    logout_link.click()
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.ID, "login-button")))
    assert "saucedemo.com" in driver.current_url
    assert driver.find_element(By.ID, "login-button").is_displayed()


# Scenario 6 - Product detail page

def test_product_detail_page_shows_correct_name(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    first_product = driver.find_elements(By.CLASS_NAME, "inventory_item_name")[0]
    expected_name = first_product.text
    first_product.click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory-item.html"))
    actual_name = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CLASS_NAME, "inventory_details_name"))
    ).text
    assert actual_name == expected_name


# Scenario 7 - Checkout form validation

def test_checkout_empty_firstname_shows_error(driver):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(VALID_USER)
    driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/cart.html"))
    driver.find_element(By.ID, "checkout").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/checkout-step-one.html"))
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.ID, "last-name"))).send_keys("User")
    driver.find_element(By.ID, "postal-code").send_keys("1000")
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "continue"))).click()
    error = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )
    assert "First Name is required" in error.text