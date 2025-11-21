import requests
from allure_commons._allure import step
from selene import browser
from selene.support.conditions import have, be
from conftest import BASE_URL, BASE_AUTH_COOKIE_NAME
from Utils import attach


def test_authorization(auth_cookies, browser_setup):
    with step("Успешная авторизация"):
        browser.open(BASE_URL)
        browser.driver.add_cookie({"name": BASE_AUTH_COOKIE_NAME, "value": auth_cookies.cookie})
        browser.open(BASE_URL)
        browser.element(".account").should(have.text(auth_cookies.login))


def test_basket_add_one_position(auth_cookies, browser_setup):
    with step("Добавление товара в корзину через API"):
        session = requests.Session()
        response = session.post(
            BASE_URL + "/addproducttocart/catalog/31/1/1"
        )
        assert response.status_code == 200
        attach.add_api_response_attaching(response.request, response, auth_cookies)
    with step("Счетчик корзины = 1 после добавления товара"):
        browser.open(BASE_URL + '/cart')
        # Прокидываем куки
        for cookie in session.cookies:
            browser.driver.add_cookie({
                'name': cookie.name,
                'value': cookie.value,
                'path': '/'
            })

        browser.driver.refresh()
        browser.open(BASE_URL + "/cart")
        browser.element(".cart-qty").should(have.text("(1)"))


def test_basket_erase(auth_cookies, browser_setup):
    with step("Очистка корзины"):
        session = requests.Session()
        response = session.post(
            BASE_URL + "/cart",
            data={
                'itemquantity5978448': '0',
                'updatecart': 'Update shopping cart',
                'discountcouponcode': '',
                'giftcardcouponcode': '',
                'CountryId': '0',
                'StateProvinceId': '0',
                'ZipPostalCode': ''
            }
        )
        assert response.status_code == 200
        attach.add_api_response_attaching(response.request, response, auth_cookies)
    with step("Счетчик корзины = 0 после очистки корзины"):
        browser.open(BASE_URL + "/cart")
        browser.driver.add_cookie({"name": BASE_AUTH_COOKIE_NAME, "value": auth_cookies.cookie})
        browser.open(BASE_URL + "/cart")
        browser.element(".cart-qty").should(have.text("(0)"))
