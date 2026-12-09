"""
Automated UI tests for Super Calculator using Page Object Model.
"""

import unittest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

# Import Page Object
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from src.calculator_page import CalculatorPage


class TestCalculator(unittest.TestCase):
    """Test suite for arithmetic operations of the Super Calculator."""

    def setUp(self):
        """Initialize browser before each test."""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1280,720")
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(5)
        self.page = CalculatorPage(self.driver)
        self.page.open()

    def tearDown(self):
        """Close browser after each test."""
        if self.driver:
            self.driver.quit()

    # ---------- Basic arithmetic operations ----------

    def test_addition(self):
        """Test addition: 5 + 3 = 8"""
        result = self.page.calculate(5, "+", 3)
        self.assertEqual(result, "8")

    def test_subtraction(self):
        """Test subtraction: 10 - 4 = 6"""
        result = self.page.calculate(10, "-", 4)
        self.assertEqual(result, "6")

    def test_multiplication(self):
        """Test multiplication: 6 * 7 = 42"""
        result = self.page.calculate(6, "*", 7)
        self.assertEqual(result, "42")

    def test_division(self):
        """Test division: 20 / 5 = 4"""
        result = self.page.calculate(20, "/", 5)
        self.assertEqual(result, "4")



    # ---------- Boundary / edge cases ----------

    def test_addition_with_zero(self):
        """Boundary: adding zero"""
        result = self.page.calculate(0, "+", 0)
        self.assertEqual(result, "0")

        result = self.page.calculate(15, "+", 0)
        self.assertEqual(result, "15")

    def test_subtraction_to_negative(self):
        """Boundary: result can be negative"""
        result = self.page.calculate(3, "-", 10)
        self.assertEqual(result, "-7")

    def test_multiplication_by_zero(self):
        """Boundary: multiply by zero"""
        result = self.page.calculate(123, "*", 0)
        self.assertEqual(result, "0")

    def test_division_by_one(self):
        """Boundary: division by 1"""
        result = self.page.calculate(42, "/", 1)
        self.assertEqual(result, "42")

    def test_large_numbers(self):
        """Boundary: relatively large numbers"""
        result = self.page.calculate(1000, "*", 1000)
        self.assertEqual(result, "1000000")

    # ---------- Division by zero handling ----------

    def test_division_by_zero(self):
        """
        Division by zero.
        Angular calculator typically returns Infinity or shows error-like value.
        We verify the result is not a normal finite number.
        """
        result = self.page.calculate(10, "/", 0)
        # The demo app shows "Infinity"
        self.assertIn(result, ("Infinity", "∞", "NaN", "Error"))

    def test_zero_divided_by_zero(self):
        """0 / 0 usually produces NaN"""
        result = self.page.calculate(0, "/", 0)
        self.assertIn(result, ("NaN", "Infinity", "∞", "Error"))

    # ---------- Combined / history smoke test ----------

    def test_multiple_operations_update_history(self):
        """Perform several calculations and check that history grows."""
        initial = self.page.get_history_count()
        self.page.calculate(2, "+", 2)
        self.page.calculate(5, "*", 5)
        after = self.page.get_history_count()
        self.assertGreaterEqual(after, initial + 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
