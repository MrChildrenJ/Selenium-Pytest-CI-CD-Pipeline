import pytest
from selenium_tests.pages import LoginPage, InventoryPage


class TestLogin:
    """Test suite for SauceDemo login functionality."""

    def test_valid_login(self, driver):
        """Standard user can log in successfully."""
        login = LoginPage(driver)
        login.open()
        login.login("standard_user", "secret_sauce")

        inventory = InventoryPage(driver)
        assert inventory.get_page_title() == "Products"

    def test_locked_out_user(self, driver):
        """Locked-out user sees error message."""
        login = LoginPage(driver)
        login.open()
        login.login("locked_out_user", "secret_sauce")

        assert login.is_error_displayed()
        assert "locked out" in login.get_error_message().lower()

    def test_invalid_credentials(self, driver):
        """Wrong password shows error message."""
        login = LoginPage(driver)
        login.open()
        login.login("standard_user", "wrong_password")

        assert login.is_error_displayed()
        assert "do not match" in login.get_error_message().lower()

    def test_empty_username(self, driver):
        """Empty username field shows validation error."""
        login = LoginPage(driver)
        login.open()
        login.login("", "secret_sauce")

        assert login.is_error_displayed()
        assert "username is required" in login.get_error_message().lower()

    def test_empty_password(self, driver):
        """Empty password field shows validation error."""
        login = LoginPage(driver)
        login.open()
        login.login("standard_user", "")

        assert login.is_error_displayed()
        assert "password is required" in login.get_error_message().lower()

    @pytest.mark.parametrize("username", [
        "standard_user",
        "problem_user",
        "performance_glitch_user",
    ])
    def test_multiple_valid_users(self, driver, username):
        """Multiple valid user types can log in."""
        login = LoginPage(driver)
        login.open()
        login.login(username, "secret_sauce")

        inventory = InventoryPage(driver)
        assert inventory.get_page_title() == "Products"
