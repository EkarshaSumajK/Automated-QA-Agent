The following Python Selenium test script addresses the requirements, including using the `unittest` framework, specific HTML selectors, `WebDriverWait`, and assertions.

**Important Note on HTML:**
The provided HTML snippet is static and lacks the JavaScript functionality to apply discounts and update prices. To make this Selenium test script functional and verifiable, I've augmented the HTML with a `total-price` element and a basic JavaScript block. This JavaScript simulates the discount application when the 'Apply Discount' button is clicked, which is necessary for the Selenium script to observe and verify the price change. In a real-world scenario, this JavaScript would already be part of the `checkout.html` file.

```python
import unittest
import os
import tempfile
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class TestDiscountCode(unittest.TestCase):

    def setUp(self):
        # 1. Prepare augmented HTML for the test
        #    - Added id="subtotal-price" and id="total-price" for price tracking.
        #    - Added id="discount-code-input" and id="apply-discount-button" for easier targeting.
        #    - Added a simple JavaScript block to simulate discount application and price update.
        #      In a real application, this logic would already exist on the page.
        self.html_content = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Checkout - E-Commerce Store</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .product {
                    border: 1px solid #ddd;
                    padding: 15px;
                    margin: 10px 0;
                }
                .add-to-cart {
                    background-color: #4CAF50;
                    color: white;
                    padding: 10px 20px;
                    border: none;
                    cursor: pointer;
                    margin: 5px;
                }
                .discount-section {
                    margin: 20px 0;
                    padding: 15px;
                    background-color: #f9f9f9;
                    border: 1px solid #ddd;
                }
                .discount-input {
                    padding: 8px;
                    width: 200px;
                    margin-right: 10px;
                }
                .apply-discount {
                    background-color: #2196F3;
                    color: white;
                    padding: 8px 15px;
                    border: none;
                    cursor: pointer;
                }
                .error-message {
                    color: red;
                    font-size: 12px;
                    margin-top: 5px;
                }
                .user-form {
                    margin: 20px 0;
                }
                .form-group {
                    margin: 15px 0;
                }
                .form-group label {
                    display: block;
                    margin-bottom: 5px;
                    font-weight: bold;
                }
                .form-group input {
                    width: 100%;
                    padding: 8px;
                    border: 1px solid #ddd;
                    border-radius: 4px;
                }
                .shipping-section, .payment-section {
                    margin: 20px 0;
                    padding: 15px;
                    border: 1px solid #ddd;
                }
                .radio-group {
                    margin: 10px 0;
                }
                .radio-group input[type="radio"] {
                    width: auto;
                    margin-right: 10px;
                }
                .summary-section {
                    margin: 20px 0;
                    padding: 15px;
                    background-color: #e6f7ff;
                    border: 1px solid #a8d5e2;
                }
                .summary-section h2 {
                    margin-top: 0;
                }
                .summary-section p {
                    margin: 5px 0;
                }
                .discount-success-message {
                    color: green;
                    font-weight: bold;
                    margin-top: 10px;
                }
            </style>
        </head>
        <body>
            <h1>Checkout</h1>

            <!-- Example Product - For a real test, you'd add this to cart -->
            <div class="product">
                <h3>Product X</h3>
                <p>Price: $<span class="product-price">100.00</span></p>
                <button class="add-to-cart" data-price="100.00">Add to Cart</button>
            </div>

            <div class="summary-section">
                <h2>Order Summary</h2>
                <p>Subtotal: $<span id="subtotal-price">100.00</span></p> <!-- Initial subtotal -->
                <p>Total: $<span id="total-price">100.00</span></p> <!-- This is what we'll observe for changes -->
            </div>

            <div class="discount-section">
                <h3>Discount Code</h3>
                <input type="text" class="discount-input" id="discount-code-input" placeholder="Enter code">
                <button class="apply-discount" id="apply-discount-button">Apply Discount</button>
                <div id="discount-message" class="error-message"></div>
                <div id="discount-success" class="discount-success-message" style="display:none;">Discount applied!</div>
            </div>

            <div class="user-form">
                <h3>Customer Information</h3>
                <div class="form-group">
                    <label for="name">Name:</label>
                    <input type="text" id="name" name="name" required>
                </div>
                <div class="form-group">
                    <label for="email">Email:</label>
                    <input type="email" id="email" name="email" required>
                </div>
            </div>

            <div class="shipping-section">
                <h3>Shipping Options</h3>
                <div class="radio-group">
                    <input type="radio" id="standard-shipping" name="shipping" value="standard" checked>
                    <label for="standard-shipping">Standard Shipping (Free)</label>
                </div>
                <div class="radio-group">
                    <input type="radio" id="express-shipping" name="shipping" value="express">
                    <label for="express-shipping">Express Shipping ($10.00)</label>
                </div>
            </div>

            <div class="payment-section">
                <h3>Payment Details</h3>
                <div class="form-group">
                    <label for="card-number">Card Number:</label>
                    <input type="text" id="card-number" name="card-number" required>
                </div>
                <button class="pay-now">Pay Now</button>
            </div>

            <!-- JavaScript to simulate discount application -->
            <script>
                document.addEventListener('DOMContentLoaded', function() {
                    const discountInput = document.getElementById('discount-code-input');
                    const applyButton = document.getElementById('apply-discount-button');
                    const discountMessage = document.getElementById('discount-message');
                    const discountSuccess = document.getElementById('discount-success');
                    const subtotalPriceSpan = document.getElementById('subtotal-price');
                    const totalPriceSpan = document.getElementById('total-price');

                    let subtotal = parseFloat(subtotalPriceSpan.textContent);
                    let currentTotal = subtotal;

                    // Initial setup for total price (ensure it's formatted)
                    totalPriceSpan.textContent = currentTotal.toFixed(2);

                    applyButton.addEventListener('click', function() {
                        const code = discountInput.value;
                        if (code === 'SAVE15') {
                            const discountFactor = 0.15;
                            currentTotal = subtotal * (1 - discountFactor);
                            totalPriceSpan.textContent = currentTotal.toFixed(2);
                            discountMessage.style.display = 'none';
                            discountSuccess.style.display = 'block';
                        } else {
                            discountMessage.textContent = 'Invalid discount code.';
                            discountMessage.style.display = 'block';
                            discountSuccess.style.display = 'none';
                            // If an invalid code is applied, reset total to subtotal if it was previously discounted
                            currentTotal = subtotal;
                            totalPriceSpan.textContent = currentTotal.toFixed(2);
                        }
                    });
                });
            </script>
        </body>
        </html>
        """

        # Create a temporary HTML file
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html')
        self.temp_file.write(self.html_content)
        self.temp_file.close()
        self.page_url = f"file:///{self.temp_file.name}"

        # Initialize WebDriver (using Chrome, ensure chromedriver is in PATH or specified)
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.driver.get(self.page_url)
        self.wait = WebDriverWait(self.driver, 10) # WebDriverWait for up to 10 seconds

    def test_apply_valid_discount_code_save15(self):
        try:
            # 1. Get the initial subtotal and total prices
            initial_subtotal_element = self.wait.until(EC.visibility_of_element_located((By.ID, "subtotal-price")))
            initial_subtotal_price_str = initial_subtotal_element.text
            initial_subtotal_price = float(initial_subtotal_price_str)

            initial_total_element = self.wait.until(EC.visibility_of_element_located((By.ID, "total-price")))
            initial_total_price_str = initial_total_element.text
            initial_total_price = float(initial_total_price_str)

            # Ensure initial total matches subtotal before discount
            self.assertAlmostEqual(initial_total_price, initial_subtotal_price, places=2,
                                   msg="Initial total price does not match subtotal price.")

            # 2. Locate the discount code input and button
            discount_input = self.wait.until(EC.visibility_of_element_located((By.ID, "discount-code-input")))
            apply_discount_button = self.wait.until(EC.element_to_be_clickable((By.ID, "apply-discount-button")))

            # 3. Enter the valid discount code 'SAVE15'
            discount_input.send_keys("SAVE15")

            # 4. Click the 'Apply Discount' button
            apply_discount_button.click()

            # 5. Wait for the total price to update and verify the discount message
            # We expect the total-price element's text to change.
            # Using text_to_be_present_in_element to wait for the new discounted value.
            # Calculate expected discounted price
            expected_total_price = initial_subtotal_price * (1 - 0.15)
            
            # Wait for the total price text to reflect the expected discounted value
            # Note: EC.text_to_be_present_in_element_value is for input fields.
            # For a span, we check EC.text_to_be_present_in_element.
            # However, since the text might update dynamically, waiting for the *element itself*
            # to contain the *exact* expected string might be too strict if there are slight
            # variations or intermediate states. A more robust check is to wait for the element
            # to be visible, then retrieve its text and compare.
            self.wait.until(lambda driver: float(driver.find_element(By.ID, "total-price").text) == round(expected_total_price, 2))

            # 6. Get the final total price after applying the discount
            final_total_element = self.driver.find_element(By.ID, "total-price")
            final_total_price = float(final_total_element.text)

            # Verify discount success message
            discount_success_message = self.wait.until(EC.visibility_of_element_located((By.ID, "discount-success")))
            self.assertTrue(discount_success_message.is_displayed(), "Discount success message was not displayed.")
            self.assertEqual(discount_success_message.text, "Discount applied!", "Discount success message text is incorrect.")

            # 7. Assert that the total price is reduced by 15%
            self.assertAlmostEqual(final_total_price, expected_total_price, places=2,
                                   msg=f"Expected total price {expected_total_price:.2f} but got {final_total_price:.2f} after discount.")

        except TimeoutException:
            self.fail("Timed out waiting for elements or price update.")
        except Exception as e:
            self.fail(f"An error occurred during the test: {e}")

    def tearDown(self):
        # 4. Close the browser
        if self.driver:
            self.driver.quit()
        # Clean up the temporary HTML file
        if os.path.exists(self.temp_file.name):
            os.remove(self.temp_file.name)

if __name__ == "__main__":
    unittest.main(argv=['first-arg-is-ignored'], exit=False)

```