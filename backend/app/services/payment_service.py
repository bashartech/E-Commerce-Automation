import stripe
from app.database import settings
import os

stripe.api_key = os.getenv("STRIPE_SECRET_KEY", settings.SECRET_KEY)

def create_payment_intent(amount: float, order_id: str):
    """
    Create a Stripe payment intent

    Args:
        amount: Amount in dollars
        order_id: Order ID for metadata

    Returns:
        Stripe PaymentIntent object
    """
    try:
        intent = stripe.PaymentIntent.create(
            amount=int(amount * 100),  # Convert to cents
            currency="usd",
            metadata={"order_id": order_id},
            automatic_payment_methods={"enabled": True}
        )
        return intent
    except stripe.error.StripeError as e:
        raise Exception(f"Stripe error: {str(e)}")

def confirm_payment(payment_intent_id: str):
    """
    Confirm a payment intent status

    Args:
        payment_intent_id: Stripe payment intent ID

    Returns:
        Boolean indicating if payment succeeded
    """
    try:
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        return intent.status == "succeeded"
    except stripe.error.StripeError as e:
        raise Exception(f"Stripe error: {str(e)}")

def create_checkout_session(order_id: str, amount: float, success_url: str, cancel_url: str):
    """
    Create a Stripe checkout session

    Args:
        order_id: Order ID
        amount: Amount in dollars
        success_url: URL to redirect on success
        cancel_url: URL to redirect on cancel

    Returns:
        Stripe Checkout Session object
    """
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": f"Order {order_id}",
                    },
                    "unit_amount": int(amount * 100),
                },
                "quantity": 1,
            }],
            mode="payment",
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={"order_id": order_id}
        )
        return session
    except stripe.error.StripeError as e:
        raise Exception(f"Stripe error: {str(e)}")
