from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage


class CheckoutPage(BasePage):
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    FINISH_BUTTON = (By.ID, "finish")
    CANCEL_BUTTON = (By.ID, "cancel")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    SUMMARY_SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    SUMMARY_TAX = (By.CLASS_NAME, "summary_tax_label")
    SUMMARY_TOTAL = (By.CLASS_NAME, "summary_total_label")

    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
    COMPLETE_TEXT = (By.CSS_SELECTOR, "[data-test='complete-text']")

    def fill_info(self, first_name, last_name, postal_code):
        self._fill_field(self.FIRST_NAME, first_name)
        self._fill_field(self.LAST_NAME, last_name)
        self._fill_field(self.POSTAL_CODE, postal_code)

    def _fill_field(self, locator, value):
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        element.click()
        element.clear()
        element.send_keys(value)

    def continue_checkout(self):
        self.click(self.CONTINUE_BUTTON)

    def finish_checkout(self):
        self.click(self.FINISH_BUTTON)

    def cancel(self):
        self.click(self.CANCEL_BUTTON)

    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    def get_subtotal(self):
        text = self.get_text(self.SUMMARY_SUBTOTAL)
        return float(text.split("$")[1])

    def get_tax(self):
        text = self.get_text(self.SUMMARY_TAX)
        return float(text.split("$")[1])

    def get_total(self):
        text = self.get_text(self.SUMMARY_TOTAL)
        return float(text.split("$")[1])

    def get_completion_header(self):
        return self.get_text(self.COMPLETE_HEADER)

    def is_order_complete(self):
        return self.is_visible(self.COMPLETE_HEADER)
