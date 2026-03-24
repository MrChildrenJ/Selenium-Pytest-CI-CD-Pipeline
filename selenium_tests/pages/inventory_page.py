from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage


class InventoryPage(BasePage):
    PRODUCT_SORT = (By.CLASS_NAME, "product_sort_container")
    INVENTORY_ITEMS = (By.CLASS_NAME, "inventory_item")
    ITEM_PRICES = (By.CLASS_NAME, "inventory_item_price")
    ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    def get_page_title(self):
        return self.get_text((By.CLASS_NAME, "title"))

    def add_item_to_cart_by_name(self, item_name):
        items = self.driver.find_elements(*self.INVENTORY_ITEMS)
        for item in items:
            name = item.find_element(By.CLASS_NAME, "inventory_item_name").text
            if name == item_name:
                item.find_element(By.TAG_NAME, "button").click()
                return
        raise ValueError(f"Item '{item_name}' not found")

    def add_first_n_items(self, n=1):
        items = self.driver.find_elements(*self.INVENTORY_ITEMS)
        added = []
        for item in items[:n]:
            name = item.find_element(By.CLASS_NAME, "inventory_item_name").text
            item.find_element(By.TAG_NAME, "button").click()
            added.append(name)
        return added

    def get_cart_count(self):
        try:
            return int(self.get_text(self.CART_BADGE))
        except Exception:
            return 0

    def go_to_cart(self):
        self.click(self.CART_LINK)

    def sort_by(self, option_value):
        from selenium.webdriver.support.ui import Select
        select = Select(self.find(self.PRODUCT_SORT))
        select.select_by_value(option_value)

    def get_item_prices(self):
        price_elements = self.driver.find_elements(*self.ITEM_PRICES)
        return [float(el.text.replace("$", "")) for el in price_elements]

    def get_item_names(self):
        name_elements = self.driver.find_elements(*self.ITEM_NAMES)
        return [el.text for el in name_elements]
