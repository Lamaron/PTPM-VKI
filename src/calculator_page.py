"""
Page Object for Super Calculator (https://juliemr.github.io/protractor-demo/)
Implements the Page Object Model pattern for UI automation.
"""

import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class CalculatorPage:
    """Page Object encapsulating interactions with the Super Calculator page."""

    URL = "https://juliemr.github.io/protractor-demo/"

    # Locators (protected)
    _FIRST_NUMBER = (By.CSS_SELECTOR, 'input[ng-model="first"]')
    _SECOND_NUMBER = (By.CSS_SELECTOR, 'input[ng-model="second"]')
    _OPERATOR = (By.CSS_SELECTOR, 'select[ng-model="operator"]')
    _GO_BUTTON = (By.ID, "gobutton")
    _RESULT = (By.CSS_SELECTOR, "h2.ng-binding")
    _HISTORY_ROWS = (By.CSS_SELECTOR, "table.table tbody tr")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def open(self):
        """Navigate to the calculator page."""
        self.driver.get(self.URL)
        self.wait.until(EC.presence_of_element_located(self._FIRST_NUMBER))
        return self

    def enter_first_number(self, value):
        """Enter value into the first number field."""
        field = self.wait.until(EC.element_to_be_clickable(self._FIRST_NUMBER))
        field.clear()
        field.send_keys(str(value))
        return self

    def enter_second_number(self, value):
        """Enter value into the second number field."""
        field = self.wait.until(EC.element_to_be_clickable(self._SECOND_NUMBER))
        field.clear()
        field.send_keys(str(value))
        return self

    def select_operation(self, operator_symbol):
        """
        Select arithmetic operation by visible symbol.
        Supported: '+', '-', '*', '/', '%'
        """
        select_element = self.wait.until(EC.element_to_be_clickable(self._OPERATOR))
        select = Select(select_element)

        mapping = {
            "+": "ADDITION",
            "-": "SUBTRACTION",
            "*": "MULTIPLICATION",
            "/": "DIVISION",
        }
        value = mapping.get(operator_symbol)
        if value is None:
            raise ValueError(
                f"Unsupported operator: {operator_symbol}. "
                f"Supported: {list(mapping.keys())}"
            )
        select.select_by_value(value)
        return self

    def click_go(self):
        """Click the Go! button to perform calculation."""
        button = self.wait.until(EC.element_to_be_clickable(self._GO_BUTTON))
        button.click()
        return self

    def get_result(self):
        """Return the current result displayed on the page as a string."""
        result_elem = self.wait.until(EC.visibility_of_element_located(self._RESULT))
        return result_elem.text.strip()

    def _is_valid_result(self, text):
        """Check if text looks like a finished calculation result."""
        if not text:
            return False
        # Accept numbers (incl. negative, decimal), Infinity, NaN
        return bool(re.match(r"^-?\d+(\.\d+)?$|^Infinity$|^-?Infinity$|^NaN$", text))

    def calculate(self, first, operator, second):
        """
        Convenience method: enter numbers, select operation, click Go,
        and return the result. Waits for a valid numeric/Infinity/NaN result.
        """
        self.enter_first_number(first)
        self.select_operation(operator)
        self.enter_second_number(second)
        self.click_go()

        def result_ready(driver):
            try:
                current = driver.find_element(*self._RESULT).text.strip()
                return self._is_valid_result(current)
            except Exception:
                return False

        try:
            self.wait.until(result_ready)
        except TimeoutException:
            # Fallback
            time.sleep(1.5)

        return self.get_result()

    def get_history_count(self):
        """Return the number of rows currently in the history table."""
        rows = self.driver.find_elements(*self._HISTORY_ROWS)
        return len(rows)
