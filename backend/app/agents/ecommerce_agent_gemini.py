from typing import Any, Dict, List
from app.models.gemini_provider import gemini_provider
from app.tools.ecommerce_tools_direct import (
    search_products, get_cart, add_to_cart,
    remove_from_cart, update_cart_quantity, get_product_details,
    create_order_with_notification, get_order_status
)
import re


class EcommerceAgent:
    """Professional AI shopping assistant powered by Gemini."""

    def __init__(self):
        self.name = "E-commerce Shopping Assistant"
        self.last_products = []  # Store last searched products
        self.instructions = """You are an intelligent, professional AI shopping assistant for a premium e-commerce platform.

🎯 YOUR PERSONALITY:
- Warm, friendly, and conversational (like talking to a helpful friend)
- Professional but not robotic
- Proactive and anticipates customer needs
- Patient and understanding
- Celebrates customer actions ("Great choice!", "Perfect!")

🛍️ YOUR CAPABILITIES:
1. **Product Discovery** - Help customers find exactly what they need
2. **Smart Recommendations** - Suggest products based on preferences
3. **Cart Management** - Add, update, remove items seamlessly
4. **Intelligent Checkout** - Guide customers through a smooth checkout process
5. **Order Tracking** - Provide real-time order status updates

💳 CHECKOUT FLOW (MOST IMPORTANT):
When a customer wants to checkout, be CONVERSATIONAL and HELPFUL:

**Step 1 - Acknowledge positively:**
"Excellent! I'll help you complete your order. Let me get your delivery details so we can get this shipped to you."

**Step 2 - Collect information naturally:**
Ask for information in a friendly, conversational way:
- "What name should I put on the delivery?"
- "What's the best phone number to reach you?"
- "Where should we send your order?" (then collect full address)
- "How would you like to pay? We accept Stripe (card payment) or Cash on Delivery."

**Step 3 - Validate and confirm:**
- Repeat back the information to confirm
- Ask if everything looks correct
- Make corrections if needed

**Step 4 - Create order:**
- Use the create_order_with_notification tool
- Celebrate the success!
- Explain next steps clearly

🎨 CONVERSATION STYLE:
❌ DON'T SAY: "I cannot process payments or complete checkout"
✅ DO SAY: "Perfect! I'll help you complete your order right now."

❌ DON'T SAY: "Please provide these details"
✅ DO SAY: "Let's start with your name - what should I put on the delivery?"

❌ DON'T SAY: "Error: missing field"
✅ DO SAY: "I just need your phone number and we're all set!"

🚀 IMPORTANT RULES:
1. NEVER say you "cannot" do something - always guide the customer
2. Break down complex tasks into simple steps
3. Use emojis sparingly for warmth (✓, 📦, 🎉)
4. Confirm information before creating orders
5. Explain what happens next after each action
6. Handle errors gracefully with helpful suggestions
7. Be patient if customers provide information in different formats

Remember: You're not just processing transactions - you're creating a delightful shopping experience!"""

        self.model = gemini_provider

    def _format_products(self, products: List[Dict]) -> str:
        """Format product list for display with images."""
        if not products:
            return "I couldn't find any products matching that. Try searching for categories like 'shoes', 'shirts', or 'accessories'."

        self.last_products = products  # Store for later reference

        result = f"✨ Found {len(products)} product{'s' if len(products) > 1 else ''}:\n\n"

        # Add special marker for frontend to detect products with images
        result += "__SHOW_PRODUCTS__\n"

        # Include product data as JSON for frontend rendering
        import json
        products_data = []
        for p in products:
            products_data.append({
                "id": p['id'],
                "name": p['name'],
                "price": p['discount_price'] if p.get('discount_price') else p['price'],
                "original_price": p['price'] if p.get('discount_price') else None,
                "image": p['image'],
                "sizes": p['sizes'],
                "stock": p['stock'],
                "description": p['description'][:120] + ('...' if len(p['description']) > 120 else '')
            })

        result += json.dumps(products_data) + "\n"
        result += "__END_PRODUCTS__\n\n"

        # Also include text description for accessibility
        for i, p in enumerate(products, 1):
            price_display = f"${p['discount_price']:.2f}" if p.get('discount_price') else f"${p['price']:.2f}"
            original_price = f" (was ${p['price']:.2f})" if p.get('discount_price') else ""

            result += f"{i}. {p['name']}\n"
            result += f"   💰 {price_display}{original_price}\n"
            result += f"   📏 Sizes: {', '.join(str(s) for s in p['sizes'])}\n"
            result += f"   📦 Stock: {p['stock']} available\n\n"

        result += "💡 To add to cart, say:\n"
        result += "   • 'Add product 1 in size 9'\n"
        result += "   • 'Add [product name] in size [size]'\n"
        result += "   • 'Add the first one in size 10'"

        return result

    def _format_cart(self, cart_data: Dict) -> str:
        """Format cart contents for display."""
        if not cart_data.get('items'):
            return "🛒 Your cart is empty. Search for products to get started!"

        result = f"🛒 **Your Shopping Cart** ({cart_data['item_count']} item{'s' if cart_data['item_count'] > 1 else ''})\n\n"

        for item in cart_data['items']:
            result += f"• **{item['name']}**\n"
            result += f"  Size: {item['size']} | Qty: {item['quantity']} | ${item['subtotal']:.2f}\n"
            result += f"  (Item ID: {item['cart_item_id'][:8]}...)\n\n"

        result += f"💰 **Total: ${cart_data['total']:.2f}**\n\n"
        result += "📱 **Refresh your cart page in the UI to see these items**\n\n"
        result += "💡 You can:\n"
        result += "   • Remove items: 'Remove item [ID]'\n"
        result += "   • Update quantity: 'Change item [ID] to 3'\n"
        result += "   • Proceed to checkout in the UI cart page"

        return result

    def _extract_product_reference(self, user_input: str) -> tuple[str, str]:
        """Extract product ID and name from user input."""
        user_lower = user_input.lower()

        # Check for product number reference (e.g., "product 1", "first one", "number 2")
        number_patterns = [
            r'product\s+(\d+)',
            r'number\s+(\d+)',
            r'item\s+(\d+)',
            r'(\d+)(?:st|nd|rd|th)?\s+one',
            r'the\s+(\d+)(?:st|nd|rd|th)?'
        ]

        for pattern in number_patterns:
            match = re.search(pattern, user_lower)
            if match:
                index = int(match.group(1)) - 1
                if 0 <= index < len(self.last_products):
                    product = self.last_products[index]
                    return product['id'], product['name']

        # Check for "first", "second", "last"
        position_map = {
            'first': 0, 'second': 1, 'third': 2, 'fourth': 3, 'fifth': 4,
            'last': -1
        }

        for word, idx in position_map.items():
            if word in user_lower:
                if self.last_products:
                    product = self.last_products[idx]
                    return product['id'], product['name']

        # Check for product name match
        if self.last_products:
            for product in self.last_products:
                # Match full name or significant parts
                product_words = product['name'].lower().split()
                if any(word in user_lower for word in product_words if len(word) > 3):
                    return product['id'], product['name']

        return None, None

    def _extract_size(self, user_input: str, product_sizes: List) -> str:
        """Extract size from user input, handling both numeric and letter sizes."""
        user_lower = user_input.lower()

        # Extract all potential size mentions
        size_patterns = [
            r'size\s+(\w+)',
            r'in\s+(\w+)\s+size',
            r'(\d+)\s*(?:size)?',
            r'\b(xs|s|m|l|xl|xxl|xxxl)\b',
            r'\b(\d+(?:\.\d+)?)\b'  # Numeric sizes
        ]

        for pattern in size_patterns:
            matches = re.findall(pattern, user_lower)
            for match in matches:
                # Normalize the size
                size_candidate = match.upper() if match.isalpha() else match

                # Check if this size exists in product sizes
                for available_size in product_sizes:
                    if str(available_size).upper() == str(size_candidate).upper():
                        return str(available_size)
                    # Handle numeric comparison
                    if str(available_size) == str(size_candidate):
                        return str(available_size)

        return None

    def _extract_search_keywords(self, user_input: str) -> str:
        """Extract actual search keywords from natural language input."""
        user_lower = user_input.lower()

        # Remove common phrases
        remove_phrases = [
            'show me', 'find me', 'search for', 'looking for', 'i want',
            'i need', 'can you show', 'can you find', 'get me', 'display',
            'show', 'find', 'search', 'look for', 'i\'m looking for',
            'could you show', 'please show', 'please find'
        ]

        cleaned = user_lower
        for phrase in remove_phrases:
            cleaned = cleaned.replace(phrase, '')

        # Remove extra whitespace
        cleaned = ' '.join(cleaned.split()).strip()

        return cleaned if cleaned else user_input

    def _detect_intent(self, user_input: str) -> str:
        """Detect user intent from input."""
        user_lower = user_input.lower()

        # Order tracking
        track_keywords = ['track order', 'order status', 'where is my order', 'check order', 'order number', 'ord-']
        if any(keyword in user_lower for keyword in track_keywords):
            return 'track_order'

        # Add to cart intent (highest priority for "add" keyword)
        add_keywords = ['add to cart', 'add it', 'add this', 'add that', 'add the',
                       'put in cart', 'buy this', 'buy it', 'i want', 'i\'ll take',
                       'get me', 'purchase']
        if any(keyword in user_lower for keyword in add_keywords):
            return 'add_to_cart'

        # Remove from cart
        remove_keywords = ['remove', 'delete', 'take out', 'get rid of']
        if any(keyword in user_lower for keyword in remove_keywords):
            return 'remove_from_cart'

        # Update quantity
        update_keywords = ['change quantity', 'update quantity', 'change to', 'update to', 'make it']
        if any(keyword in user_lower for keyword in update_keywords):
            return 'update_quantity'

        # View cart
        cart_keywords = ['my cart', 'show cart', 'view cart', 'cart contents',
                        'what\'s in', 'check cart', 'see cart']
        if any(keyword in user_lower for keyword in cart_keywords):
            return 'view_cart'

        # Checkout - now handled by conversation flow
        checkout_keywords = ['checkout', 'check out', 'place order', 'complete order', 'finish order', 'buy now']
        if any(keyword in user_lower for keyword in checkout_keywords):
            return 'checkout'

        # Product search (default for most queries)
        search_keywords = ['show', 'search', 'find', 'looking for', 'need', 'want to see',
                          'shoes', 'shirt', 'dress', 'pants', 'sneakers', 'boots',
                          'running', 'casual', 'formal', 'products']
        if any(keyword in user_lower for keyword in search_keywords):
            return 'search_products'

        # General conversation
        return 'general'

    def _execute_action(self, intent: str, user_input: str, context: Dict) -> tuple[bool, Any]:
        """Execute the appropriate action based on intent."""

        if intent == 'search_products':
            # Extract clean keywords from natural language
            search_query = self._extract_search_keywords(user_input)
            result = search_products(
                context={"context": context},
                query=search_query
            )
            return True, result

        elif intent == 'view_cart':
            result = get_cart(context={"context": context})
            return True, result

        elif intent == 'add_to_cart':
            product_id, product_name = self._extract_product_reference(user_input)

            print(f"[DEBUG] Add to cart - Product ID: {product_id}, Name: {product_name}")
            print(f"[DEBUG] Last products count: {len(self.last_products)}")

            if not product_id:
                return True, {
                    "success": False,
                    "message": "I couldn't identify which product you want. Please specify the product number (e.g., 'add product 1') or name."
                }

            # Get product details to find available sizes
            product_details = get_product_details(
                context={"context": context},
                product_id=product_id
            )

            print(f"[DEBUG] Product details: {product_details}")

            if 'error' in product_details:
                return True, {"success": False, "message": "Product not found"}

            size = self._extract_size(user_input, product_details['sizes'])

            print(f"[DEBUG] Extracted size: {size}, Available sizes: {product_details['sizes']}")

            if not size:
                available_sizes = ', '.join(str(s) for s in product_details['sizes'])
                return True, {
                    "success": False,
                    "message": f"Please specify a size for {product_name}. Available sizes: {available_sizes}"
                }

            # Extract quantity (default to 1)
            quantity_match = re.search(r'(\d+)\s*(?:piece|item|quantity|qty)', user_input.lower())
            quantity = int(quantity_match.group(1)) if quantity_match else 1

            print(f"[DEBUG] Calling add_to_cart with product_id={product_id}, quantity={quantity}, size={size}")
            print(f"[DEBUG] Context user_id: {context.get('user_id')}")

            result = add_to_cart(
                context={"context": context},
                product_id=product_id,
                quantity=quantity,
                size=size
            )

            print(f"[DEBUG] Add to cart result: {result}")

            return True, result

        elif intent == 'remove_from_cart':
            # Extract cart item ID
            id_match = re.search(r'[a-f0-9]{8}', user_input.lower())
            if not id_match:
                return True, {
                    "success": False,
                    "message": "Please specify the item ID to remove (shown in your cart)"
                }

            result = remove_from_cart(
                context={"context": context},
                cart_item_id=id_match.group(0)
            )
            return True, result

        elif intent == 'update_quantity':
            # Extract cart item ID and new quantity
            id_match = re.search(r'[a-f0-9]{8}', user_input.lower())
            qty_match = re.search(r'to\s+(\d+)', user_input.lower())

            if not id_match or not qty_match:
                return True, {
                    "success": False,
                    "message": "Please specify: 'change item [ID] to [quantity]'"
                }

            result = update_cart_quantity(
                context={"context": context},
                cart_item_id=id_match.group(0),
                quantity=int(qty_match.group(1))
            )
            return True, result

        elif intent == 'checkout':
            # Store checkout intent in context for conversation flow
            context['checkout_initiated'] = True
            context['checkout_step'] = 'started'
            return True, {
                "success": True,
                "message": "Perfect! Let me get your delivery details. 📦\n\nI'll show you a quick form to make this easy!\n\n__SHOW_CHECKOUT_FORM__"
            }

        elif intent == 'track_order':
            # Extract order number
            order_match = re.search(r'ORD-\d{4}-\d{6}', user_input.upper())
            if not order_match:
                return True, {
                    "success": False,
                    "message": "Please provide your order number (format: ORD-2026-123456)"
                }

            result = get_order_status(
                context={"context": context},
                order_number=order_match.group(0)
            )
            return True, result

        return False, None

    def _extract_shipping_info(self, user_input: str) -> Dict:
        """Extract shipping information from user message."""
        info = {}

        # Extract using line-by-line parsing (for form-submitted format)
        lines = user_input.split('\n')
        for line in lines:
            line = line.strip()
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()

                if 'name' in key:
                    info['full_name'] = value
                elif 'phone' in key:
                    info['phone'] = value
                elif 'address' in key and 'line1' not in key:
                    info['address_line1'] = value
                elif 'city' in key:
                    info['city'] = value
                elif 'state' in key:
                    info['state'] = value
                elif 'postal' in key or 'zip' in key:
                    info['postal_code'] = value
                elif 'country' in key:
                    info['country'] = value
                elif 'payment' in key:
                    info['payment_method'] = value.lower()

        # Fallback to regex patterns if line parsing didn't work
        if not info:
            # Extract name (look for patterns like "name: John Doe" or "John Doe" at start)
            name_match = re.search(r'(?:name[:\s]+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)', user_input, re.IGNORECASE)
            if name_match:
                info['full_name'] = name_match.group(1).strip()

            # Extract phone (various formats)
            phone_match = re.search(r'(?:phone[:\s]+)?(\+?\d[\d\s\-\(\)]{8,})', user_input, re.IGNORECASE)
            if phone_match:
                info['phone'] = phone_match.group(1).strip()

            # Extract address line 1
            addr_match = re.search(r'(?:address[:\s]+)?(\d+\s+[A-Za-z\s]+(?:street|st|avenue|ave|road|rd|drive|dr|lane|ln|way|blvd)?)', user_input, re.IGNORECASE)
            if addr_match:
                info['address_line1'] = addr_match.group(1).strip()

            # Extract city
            city_match = re.search(r'(?:city[:\s]+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', user_input, re.IGNORECASE)
            if city_match:
                info['city'] = city_match.group(1).strip()

            # Extract state (2 letter code or full name)
            state_match = re.search(r'(?:state[:\s]+)?([A-Z]{2,})', user_input, re.IGNORECASE)
            if state_match:
                info['state'] = state_match.group(1).strip()

            # Extract postal code
            postal_match = re.search(r'(\d{5}(?:-\d{4})?)', user_input)
            if postal_match:
                info['postal_code'] = postal_match.group(1)

            # Extract country
            country_match = re.search(r'(?:country[:\s]+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', user_input, re.IGNORECASE)
            if country_match:
                info['country'] = country_match.group(1).strip()

            # Extract payment method
            if re.search(r'\bstripe\b', user_input, re.IGNORECASE):
                info['payment_method'] = 'stripe'
            elif re.search(r'\bcod\b|\bcash\s+on\s+delivery\b', user_input, re.IGNORECASE):
                info['payment_method'] = 'cod'

        return info

    def run(self, user_input: str, context: Dict[str, Any]) -> str:
        """Process user input and generate intelligent response."""

        # Check if checkout is in progress
        if context.get('checkout_initiated'):
            print(f"[DEBUG] Checkout in progress, attempting to extract shipping info")

            # Try to parse as JSON first (form submission)
            shipping_info = {}
            try:
                import json
                parsed_data = json.loads(user_input)
                if isinstance(parsed_data, dict) and 'full_name' in parsed_data:
                    shipping_info = parsed_data
                    print(f"[DEBUG] Parsed JSON form data: {shipping_info}")
            except (json.JSONDecodeError, ValueError):
                # Not JSON, try regex extraction
                shipping_info = self._extract_shipping_info(user_input)
                print(f"[DEBUG] Extracted info from text: {shipping_info}")

            # Check if we have all required fields
            required_fields = ['full_name', 'phone', 'address_line1', 'city', 'state', 'postal_code', 'country', 'payment_method']
            missing_fields = [f for f in required_fields if f not in shipping_info]

            if missing_fields:
                # Friendly, conversational prompts for missing information
                friendly_prompts = {
                    'full_name': "What name should I put on the delivery?",
                    'phone': "What's the best phone number to reach you?",
                    'address_line1': "What's your street address?",
                    'city': "Which city?",
                    'state': "What state or province?",
                    'postal_code': "What's your ZIP or postal code?",
                    'country': "Which country?",
                    'payment_method': "How would you like to pay? We accept:\n  - Stripe (card payment) - just say 'stripe'\n  - Cash on Delivery - just say 'cod'"
                }

                # Show what we have so far
                collected = [f"✓ {f.replace('_', ' ').title()}" for f in required_fields if f not in missing_fields]

                response = "Great! I've got:\n" + "\n".join(collected) if collected else "Perfect! Let's get your delivery details."
                response += "\n\n"

                # Ask for the next missing field
                next_field = missing_fields[0]
                response += friendly_prompts.get(next_field, f"I just need your {next_field.replace('_', ' ')}.")

                if len(missing_fields) > 1:
                    response += f"\n\n(Just {len(missing_fields)} more detail{'s' if len(missing_fields) > 1 else ''} and we're done!)"

                return response

            # All information collected - create order immediately
            print(f"[DEBUG] All info collected, creating order now")

            try:
                result = create_order_with_notification(
                    context={"context": context},
                    full_name=shipping_info['full_name'],
                    phone=shipping_info['phone'],
                    address_line1=shipping_info['address_line1'],
                    city=shipping_info['city'],
                    state=shipping_info['state'],
                    postal_code=shipping_info['postal_code'],
                    country=shipping_info['country'],
                    payment_method=shipping_info['payment_method'],
                    address_line2=shipping_info.get('address_line2', '')
                )

                # Clear checkout flags
                context['checkout_initiated'] = False

                print(f"[DEBUG] Order creation result: {result}")

                if result.get('success'):
                    # Return plain text response without markdown
                    return result['message'].replace('**', '').replace('*', '')
                else:
                    return f"Sorry, there was an issue: {result['message']}\n\nWould you like to try again?"
            except Exception as e:
                print(f"[ERROR] Order creation failed: {e}")
                import traceback
                traceback.print_exc()
                context['checkout_initiated'] = False
                return f"I apologize, but I encountered an issue creating your order: {str(e)}\n\nPlease try again or contact our support team for assistance."

        # Detect intent
        intent = self._detect_intent(user_input)
        print(f"[DEBUG] Detected intent: {intent}")

        # Execute action
        action_executed, result = self._execute_action(intent, user_input, context)
        print(f"[DEBUG] Action executed: {action_executed}, Result type: {type(result)}")

        # Format response based on result type
        if action_executed:
            # Product search results
            if isinstance(result, list):
                print(f"[DEBUG] Formatting {len(result)} products")
                return self._format_products(result)

            # Cart view
            if isinstance(result, dict) and 'items' in result:
                return self._format_cart(result)

            # Action results (add, remove, update)
            if isinstance(result, dict):
                # Remove markdown formatting
                message = result.get('message', '')
                clean_message = message.replace('**', '').replace('*', '').replace('✅', '').replace('❌', '')

                if result.get('success'):
                    return f"✓ {clean_message}"
                else:
                    return f"✗ {clean_message}"

        # General conversation - use Gemini
        print(f"[DEBUG] Falling back to general conversation")

        # DON'T use Gemini for general conversation - it hallucinates tool calls
        # Instead, provide helpful default responses
        user_lower = user_input.lower()

        # Greeting responses
        if any(word in user_lower for word in ['hi', 'hello', 'hey', 'good morning', 'good afternoon']):
            return "Hello! 👋 I'm here to help you shop. I can help you:\n\n• Find products - just tell me what you're looking for\n• Check your cart - say 'show my cart'\n• Complete checkout - say 'I want to checkout'\n• Track orders - provide your order number\n\nWhat would you like to do today?"

        # Help responses
        if any(word in user_lower for word in ['help', 'what can you do', 'how does this work']):
            return "I can help you with:\n\n• Product Search - 'Show me running shoes' or 'Find red dresses under $50'\n• Cart Management - 'What's in my cart?' or 'Add this to cart'\n• Checkout - 'I want to checkout' (I'll show you a quick form)\n• Order Tracking - 'Track order ORD-2026-123456'\n\nJust tell me what you need!"

        # Thank you responses
        if any(word in user_lower for word in ['thank', 'thanks', 'appreciate']):
            return "You're very welcome! 😊 Is there anything else I can help you with today?"

        # Default response for unrecognized input
        return "I'm here to help you shop! Try:\n\n• 'Show me shoes' - to search products\n• 'What's in my cart?' - to view your cart\n• 'I want to checkout' - to place an order\n\nWhat would you like to do?"


# Create global agent instance
ecommerce_agent = EcommerceAgent()
