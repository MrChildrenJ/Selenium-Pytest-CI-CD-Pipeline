import pytest
from selenium_tests.pages import LoginPage, InventoryPage, CartPage, CheckoutPage


@pytest.fixture
def logged_in(driver):
    """Log in and return driver ready at inventory page."""
    login = LoginPage(driver)
    login.open()
    login.login("standard_user", "secret_sauce")
    return driver


class TestShoppingFlow:
    """End-to-end shopping flow tests for SauceDemo."""

    def test_add_single_item_to_cart(self, logged_in):
        """Adding one item increments cart badge to 1."""
        inventory = InventoryPage(logged_in)
        inventory.add_first_n_items(1)

        assert inventory.get_cart_count() == 1

    def test_add_multiple_items_to_cart(self, logged_in):
        """Adding multiple items updates cart count correctly."""
        inventory = InventoryPage(logged_in)
        inventory.add_first_n_items(3)

        assert inventory.get_cart_count() == 3

    def test_cart_contains_added_items(self, logged_in):
        """Items added to cart appear on cart page."""
        inventory = InventoryPage(logged_in)
        added_names = inventory.add_first_n_items(2)
        inventory.go_to_cart()

        cart = CartPage(logged_in)
        cart_names = cart.get_item_names()

        for name in added_names:
            assert name in cart_names

    def test_remove_item_from_cart(self, logged_in):
        """Item removed from cart decreases cart count."""
        inventory = InventoryPage(logged_in)
        added_names = inventory.add_first_n_items(2)
        inventory.go_to_cart()

        cart = CartPage(logged_in)
        assert cart.get_item_count() == 2

        cart.remove_item_by_name(added_names[0])
        assert cart.get_item_count() == 1

    def test_sort_products_by_price_low_to_high(self, logged_in):
        """Products sort correctly by price ascending."""
        inventory = InventoryPage(logged_in)
        inventory.sort_by("lohi")

        prices = inventory.get_item_prices()
        assert prices == sorted(prices)

    def test_sort_products_by_price_high_to_low(self, logged_in):
        """Products sort correctly by price descending."""
        inventory = InventoryPage(logged_in)
        inventory.sort_by("hilo")

        prices = inventory.get_item_prices()
        assert prices == sorted(prices, reverse=True)

    def test_sort_products_by_name_a_to_z(self, logged_in):
        """Products sort correctly by name A-Z."""
        inventory = InventoryPage(logged_in)
        inventory.sort_by("az")

        names = inventory.get_item_names()
        assert names == sorted(names)

    def test_complete_checkout_flow(self, logged_in):
        """Full purchase flow from add-to-cart to order confirmation."""
        # Step 1: Add items
        inventory = InventoryPage(logged_in)
        inventory.add_first_n_items(2)
        inventory.go_to_cart()

        # Step 2: Proceed to checkout
        cart = CartPage(logged_in)
        assert cart.get_item_count() == 2
        cart.proceed_to_checkout()

        # Step 3: Fill checkout info
        checkout = CheckoutPage(logged_in)
        checkout.fill_info("John", "Doe", "12345")
        checkout.continue_checkout()

        # Step 4: Verify order summary totals
        subtotal = checkout.get_subtotal()
        tax = checkout.get_tax()
        total = checkout.get_total()
        assert round(subtotal + tax, 2) == total

        # Step 5: Finish order
        checkout.finish_checkout()
        assert checkout.is_order_complete()
        assert "Thank you" in checkout.get_completion_header()

    def test_checkout_requires_first_name(self, logged_in):
        """Checkout form validates required first name field."""
        inventory = InventoryPage(logged_in)
        inventory.add_first_n_items(1)
        inventory.go_to_cart()

        cart = CartPage(logged_in)
        cart.proceed_to_checkout()

        checkout = CheckoutPage(logged_in)
        checkout.fill_info("", "Doe", "12345")
        checkout.continue_checkout()

        assert "first name is required" in checkout.get_error_message().lower()

    def test_checkout_requires_last_name(self, logged_in):
        """Checkout form validates required last name field."""
        inventory = InventoryPage(logged_in)
        inventory.add_first_n_items(1)
        inventory.go_to_cart()

        cart = CartPage(logged_in)
        cart.proceed_to_checkout()

        checkout = CheckoutPage(logged_in)
        checkout.fill_info("John", "", "12345")
        checkout.continue_checkout()

        assert "last name is required" in checkout.get_error_message().lower()

    def test_checkout_requires_postal_code(self, logged_in):
        """Checkout form validates required postal code field."""
        inventory = InventoryPage(logged_in)
        inventory.add_first_n_items(1)
        inventory.go_to_cart()

        cart = CartPage(logged_in)
        cart.proceed_to_checkout()

        checkout = CheckoutPage(logged_in)
        checkout.fill_info("John", "Doe", "")
        checkout.continue_checkout()

        assert "postal code is required" in checkout.get_error_message().lower()

    def test_continue_shopping_returns_to_inventory(self, logged_in):
        """Continue shopping button returns user to product list."""
        inventory = InventoryPage(logged_in)
        inventory.add_first_n_items(1)
        inventory.go_to_cart()

        cart = CartPage(logged_in)
        cart.continue_shopping()

        inventory = InventoryPage(logged_in)
        assert inventory.get_page_title() == "Products"
