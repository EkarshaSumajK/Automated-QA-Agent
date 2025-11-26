The provided HTML snippet is incomplete, specifically missing the dynamic cart summary and the JavaScript logic to add items to the cart, calculate the total price, and apply discounts. For a runnable Selenium script that can verify the "Total price of items is reduced by 15%", these functionalities are critical.

Therefore, I have augmented the provided `checkout.html` content within the Python script to include:
1.  A basic cart summary section (`<div class="cart-summary">`) with an element to display the total price (`<div id="cart-total-price">`).
2.  JavaScript functions (`updateCartSummary`, `applyDiscount`) to simulate adding items to the cart, calculating the running total, and applying the 'SAVE15' discount.

This augmentation makes the HTML dynamic and testable as per the requirements.

```python
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# --- Start of Augmented HTML Content ---
# The original HTML provided was incomplete for dynamic cart functionality.
# This augmented HTML includes a cart summary section and JavaScript
# to handle adding items, calculating total, and applying discounts.
html_content = """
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
        .pay-now {
            background-color: #4CAF50;
            color: white;
            padding: 15px 30px;
            font-size: 16px;
            border: none;
            cursor: pointer;
            width: 100%;
            margin-top: 20px;
        }
        .pay-now:hover {
            background-color: #45a049;
        }
        .success-message {
            color: green;
            font-size: 18px;
            font-weight: bold;
            margin-top: 20px;
            display: none;
        }
        /* Added cart summary and total price for testing purposes */
        .cart-summary {
            margin-top: 20px;
            padding: 15px;
            border: 1px solid #ccc;
            background-color: #f0f0f0;
        }
        .cart-summary h3 {
            margin-top: 0;
        }
        .cart-summary ul {
            list-style: none;
            padding: 0;
        }
        .cart-summary li {
            display: flex;
            justify-content: space-between;
            margin-bottom: 5px;
        }
        .cart-total {
            font-weight: bold;
            font-size: 1.2em;
            margin-top: 10px;
            display: flex;
            justify-content: space-between;
        }
    </style>
    <script>
        let cartItems = {};
        let rawCartTotal = 0; // Stores total before any discount

        function updateCartSummary() {
            const cartList = document.getElementById('cart-items-list');
            const cartTotalElement = document.getElementById('cart-total-price');
            cartList.innerHTML = '';
            rawCartTotal = 0; // Reset raw total

            for (const productId in cartItems) {
                const item = cartItems[productId];
                const listItem = document.createElement('li');
                listItem.textContent = `${item.name} (x${item.quantity}) - $${(item.price * item.quantity).toFixed(2)}`;
                cartList.appendChild(listItem);
                rawCartTotal += item.price * item.quantity;
            }
            // Temporarily display raw total, then apply discount if any
            cartTotalElement.textContent = `Total: $${rawCartTotal.toFixed(2)}`; 
            applyDiscount(); // Re-apply discount whenever cart changes
        }

        document.addEventListener('DOMContentLoaded', () => {
            document.querySelectorAll('.add-to-cart').forEach(button => {
                button.addEventListener('click', (event) => {
                    const productId = event.target.dataset.product;
                    const productName = event.target.closest('.product').querySelector('h2').textContent;
                    const price = parseFloat(event.target.dataset.price);

                    if (cartItems[productId]) {
                        cartItems[productId].quantity++;
                    } else {
                        cartItems[productId] = { name: productName, price: price, quantity: 1 };
                    }
                    updateCartSummary();
                });
            });
            updateCartSummary(); // Initialize cart on load
        });

        function applyDiscount() {
            const discountCodeInput = document.getElementById('discount-code');
            const discountError = document.getElementById('discount-error');
            const discountSuccess = document.getElementById('discount-success');
            const cartTotalElement = document.getElementById('cart-total-price');

            discountError.textContent = '';
            discountSuccess.textContent = '';

            let discountedTotal = rawCartTotal; // Start with the raw total

            const code = discountCodeInput.value.trim();

            if (code === 'SAVE15' && rawCartTotal > 0) {
                discountedTotal = rawCartTotal * 0.85; // 15% discount
                discountSuccess.textContent = 'Discount "SAVE15" applied! You saved 15%.';
                discountSuccess.style.color = 'green';
            } else if (code && rawCartTotal === 0) {
                discountError.textContent = 'Cannot apply discount to an empty cart.';
                discountError.style.color = 'red';
            } else if (code && code !== 'SAVE15') {
                 discountError.textContent = 'Invalid discount code.';
                 discountError.style.color = 'red';
            } else { // No code or code cleared
                // If no code is entered, the total should revert to the raw cart total
                discountedTotal = rawCartTotal;
                discountSuccess.textContent = ''; // Clear success message if discount removed
            }

            cartTotalElement.textContent = `Total: $${discountedTotal.toFixed(2)}`;
        }

        // Example: Form validation (minimal for this test)
        function validateForm() {
            let isValid = true;
            const nameInput = document.getElementById('name');
            const emailInput = document.getElementById('email');
            const nameError = document.getElementById('name-error');
            const emailError = document.getElementById('email-error');

            nameError.textContent = '';
            emailError.textContent = '';

            if (nameInput.value.trim() === '') {
                nameError.textContent = 'Name is required.';
                isValid = false;
            }
            if (!emailInput.value.includes('@') || !emailInput.value.includes('.')) {
                emailError.textContent = 'Please enter a valid email.';
                isValid = false;
            }
            return isValid;
        }
    </script>
</head>
<body>
    <h1>Checkout</h1>
    
    <div class="product">
        <h2>Product 1</h2>
        <p>Price: $100.00</p>
        <button class="add-to-cart" data-product="1" data-price="100">Add to Cart</button>
    </div>
    
    <div class="product">
        <h2>Product 2</h2>
        <p>Price: $50.00</p>
        <button class="add-to-cart" data-product="2" data-price="50">Add to Cart</button>
    </div>

    <div class="cart-summary">
        <h3>Your Cart</h3>
        <ul id="cart-items-list">
            <!-- Cart items will be listed here by JavaScript -->
        </ul>
        <div class="cart-total" id="cart-total-price">Total: $0.00</div>
    </div>
    
    <div class="discount-section">
        <h3>Discount Code</h3>
        <input type="text" id="discount-code" class="discount-input" placeholder="Enter discount code">
        <button class="apply-discount" onclick="applyDiscount()">Apply Discount</button>
        <div id="discount-error" class="error-message"></div>
        <div id="discount-success"></div>
    </div>
    
    <div class="user-form">
        <h3>Customer Information</h3>
        <div class="form-group">
            <label for="name">Full Name *</label>
            <input type="text" id="name" name="name" required>
            <div id="name-error" class="error-message"></div>
        </div>
        <div class="form-group">
            <label for="email">Email *</label>
            <input type="email" id="email" name="email" required>
            <div id="email-error" class="error-message"></div>
        </div>
        <div class="form-group">
            <label for="phone">Phone Number</label>
            <input type="tel" id="phone" name="phone">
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
            <label for="express-shipping">Express Shipping ($10)</label>
        </div>
    </div>
    
    <div class="payment-section">
        <h3>Payment Method</h3>
        <div class="radio-group">
            <input type="radio" id="credit-card" name="payment" value="credit" checked>
            <label for="credit-card">Credit Card</label>
        </div>
        <div class="radio-group">
            <input type="radio" id="paypal" name="payment" value="paypal">
            <label for="paypal">PayPal</label>
        </div>
    </div>
    
    <!-- Pay Now button and success message are part of original HTML but cut off. Re-adding for completeness. -->
    <button class="pay-now" onclick="if(validateForm()){document.getElementById('payment-success-message').style.display='block';}">Pay Now</button>
    <div id="payment-success-message" class="success-message">Payment Successful!</div>

</body>
</html>
"""
# --- End of Augmented HTML Content ---

# Create a temporary HTML file to be opened by Selenium
file_name = "checkout_test.html"
with open(file_name, "w") as f:
    f.write(html_content)

# Get the absolute path to the HTML file
html_file_path = os.path.abspath(file_name)

# Initialize WebDriver (e.g., Chrome)
driver = None
try:
    # Ensure you have the appropriate WebDriver executable in your PATH
    # or specify its path, e.g., webdriver.Chrome(service=Service('/path/to/chromedriver'))
    driver = webdriver.Chrome() 
    driver.maximize_window()
    driver.get(f"file:///{html_file_path}")

    # Initialize WebDriverWait for explicit waits
    wait = WebDriverWait(driver, 10)

    print("Navigated to the checkout page.")

    # --- Test Setup: Add items to the cart ---
    # The test case implies "cart with items", so we add a couple of products
    # to establish a base total before applying the discount.
    product1_price = 100.00
    product2_price = 50.00
    initial_cart_total_before_discount = product1_price + product2_price

    # Find and click "Add to Cart" for Product 1
    add_to_cart_btn_1 = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".product:nth-of-type(1) .add-to-cart")))
    add_to_cart_btn_1.click()
    print(f"Added Product 1 (price: ${product1_price:.2f}) to cart.")

    # Find and click "Add to Cart" for Product 2
    add_to_cart_btn_2 = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".product:nth-of-type(2) .add-to-cart")))
    add_to_cart_btn_2.click()
    print(f"Added Product 2 (price: ${product2_price:.2f}) to cart.")

    # Wait for the cart total to update after adding items
    cart_total_element = wait.until(EC.visibility_of_element_located((By.ID, "cart-total-price")))
    
    # Extract the numerical value from the cart total text (e.g., "Total: $150.00")
    current_total_text = cart_total_element.text
    initial_displayed_total = float(current_total_text.split('$')[1])
    print(f"Initial cart total displayed: ${initial_displayed_total:.2f}")

    # Assertion: Verify the initial cart total
    assert initial_displayed_total == initial_cart_total_before_discount, \
        f"Assertion Failed: Initial cart total expected ${initial_cart_total_before_discount:.2f} but got ${initial_displayed_total:.2f}"
    print(f"Initial cart total verified: ${initial_displayed_total:.2f}")

    # --- Test Scenario: Apply a valid discount code 'SAVE15' ---
    discount_code = "SAVE15"
    discount_percentage = 0.15 # 15% discount

    # Calculate the expected total after discount
    expected_discounted_total = initial_cart_total_before_discount * (1 - discount_percentage)

    # Find the discount code input field and enter the code
    discount_input_field = wait.until(EC.visibility_of_element_located((By.ID, "discount-code")))
    discount_input_field.clear() # Clear any pre-existing value
    discount_input_field.send_keys(discount_code)
    print(f"Entered discount code: '{discount_code}'")

    # Find and click the 'Apply Discount' button
    apply_discount_button = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "apply-discount")))
    apply_discount_button.click()
    print("Clicked 'Apply Discount' button.")

    # --- Expected Result: Total price of items is reduced by 15% ---

    # 1. Verify discount success message (optional but good for feedback)
    discount_success_message = wait.until(EC.visibility_of_element_located((By.ID, "discount-success")))
    print(f"Discount success message: '{discount_success_message.text}'")
    assert f'Discount "{discount_code}" applied! You saved 15%.' in discount_success_message.text, \
        "Assertion Failed: Discount success message not found or incorrect."
    print("Discount success message confirmed.")

    # 2. Verify the updated cart total price
    # Wait until the text of the total price element reflects the expected discounted value.
    # Using EC.text_to_be_present_in_element_value for input fields or
    # EC.text_to_be_present_in_element for other elements.
    # Note: Using a small tolerance (delta) for floating point comparison due to potential precision issues.
    delta = 0.01 
    wait.until(EC.text_to_be_present_in_element((By.ID, "cart-total-price"), f"Total: ${expected_discounted_total:.2f}"))
    
    updated_total_text = cart_total_element.text
    updated_total_value = float(updated_total_text.split('$')[1])
    print(f"Updated cart total displayed: ${updated_total_value:.2f}")

    # Assertion: Compare the displayed total with the calculated expected total
    assert abs(updated_total_value - expected_discounted_total) < delta, \
        f"Assertion Failed: Expected discounted total ${expected_discounted_total:.2f} but got ${updated_total_value:.2f}"
    print(f"Discounted total is correct: ${updated_total_value:.2f}")
    
    print("\nTest Passed: Valid discount code 'SAVE15' successfully reduced the total price by 15%.")

except (NoSuchElementException, TimeoutException) as e:
    print(f"Test Failed: Element not found or timed out.")
    print(f"Error details: {e}")
except AssertionError as e:
    print(f"Test Failed: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
finally:
    if driver:
        driver.quit()
        print("Browser closed.")
    # Clean up the temporary HTML file
    if os.path.exists(file_name):
        os.remove(file_name)
        print(f"Temporary HTML file '{file_name}' removed.")

```