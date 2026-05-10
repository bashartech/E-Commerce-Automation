from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session
import stripe
import os
from app.database import get_db
from app.models.order import Order, PaymentStatus, OrderStatus
from app.models.user import User
from app.services.invoice_service import invoice_service
from app.services.email_service import email_service

router = APIRouter(prefix="/api/webhooks", tags=["Webhooks"])

# Initialize Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")


@router.post("/stripe")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Handle Stripe webhook events for payment processing.

    This endpoint receives notifications from Stripe when:
    - Payment is successful
    - Payment fails
    - Payment is refunded

    On successful payment, it automatically:
    1. Updates order payment status
    2. Generates invoice PDF
    3. Sends invoice email to customer
    """
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')

    try:
        # Verify webhook signature
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except ValueError as e:
        # Invalid payload
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        raise HTTPException(status_code=400, detail="Invalid signature")

    # Handle the event
    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']

        # Extract order number from metadata
        order_number = payment_intent.get('metadata', {}).get('order_number')

        if not order_number:
            print(f"⚠️ Payment succeeded but no order_number in metadata: {payment_intent['id']}")
            return {"status": "warning", "message": "No order number found"}

        # Find order
        order = db.query(Order).filter(Order.order_number == order_number).first()

        if not order:
            print(f"⚠️ Order not found: {order_number}")
            return {"status": "warning", "message": "Order not found"}

        # Update order status
        order.payment_status = PaymentStatus.COMPLETED
        order.status = OrderStatus.CONFIRMED
        order.stripe_payment_id = payment_intent['id']
        db.commit()

        print(f"✅ Payment confirmed for order: {order_number}")

        # Generate and send invoice
        try:
            user = db.query(User).filter(User.id == order.user_id).first()

            if user:
                # Prepare order items
                order_items = []
                for item in order.items:
                    order_items.append({
                        "name": item.product.name,
                        "size": item.size,
                        "quantity": item.quantity,
                        "price": float(item.price_at_purchase),
                        "subtotal": float(item.price_at_purchase) * item.quantity
                    })

                # Generate invoice
                invoice_path = invoice_service.generate_invoice(
                    order_number=order.order_number,
                    customer_name=order.shipping_address.get('full_name', 'N/A'),
                    customer_email=user.email,
                    shipping_address=order.shipping_address,
                    order_items=order_items,
                    total_amount=float(order.total_amount),
                    payment_method=order.payment_method.value,
                    order_date=order.created_at
                )

                # Send invoice email
                email_sent = email_service.send_invoice_email(
                    customer_email=user.email,
                    customer_name=order.shipping_address.get('full_name', 'N/A'),
                    order_number=order.order_number,
                    invoice_path=invoice_path
                )

                if email_sent:
                    print(f"✅ Invoice sent to {user.email}")
                else:
                    print(f"⚠️ Failed to send invoice email to {user.email}")

        except Exception as e:
            print(f"❌ Error generating/sending invoice: {e}")

        return {"status": "success", "order_number": order_number}

    elif event['type'] == 'payment_intent.payment_failed':
        payment_intent = event['data']['object']
        order_number = payment_intent.get('metadata', {}).get('order_number')

        if order_number:
            order = db.query(Order).filter(Order.order_number == order_number).first()
            if order:
                order.payment_status = PaymentStatus.FAILED
                db.commit()
                print(f"❌ Payment failed for order: {order_number}")

        return {"status": "payment_failed", "order_number": order_number}

    elif event['type'] == 'charge.refunded':
        charge = event['data']['object']
        payment_intent_id = charge.get('payment_intent')

        # Find order by stripe_payment_id
        order = db.query(Order).filter(Order.stripe_payment_id == payment_intent_id).first()

        if order:
            order.payment_status = PaymentStatus.PENDING
            order.status = OrderStatus.CANCELLED
            db.commit()
            print(f"🔄 Refund processed for order: {order.order_number}")

        return {"status": "refunded"}

    else:
        print(f"ℹ️ Unhandled event type: {event['type']}")

    return {"status": "received"}


@router.get("/stripe/test")
def test_stripe_config():
    """Test endpoint to verify Stripe configuration."""
    try:
        # Test Stripe API key
        stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

        if not stripe.api_key or stripe.api_key == "your-stripe-secret-key":
            return {
                "configured": False,
                "message": "Stripe API key not configured. Set STRIPE_SECRET_KEY in .env"
            }

        # Try to list payment intents (will fail if key is invalid)
        stripe.PaymentIntent.list(limit=1)

        return {
            "configured": True,
            "message": "Stripe is properly configured",
            "webhook_secret_set": bool(webhook_secret and webhook_secret != "your-stripe-webhook-secret")
        }
    except stripe.error.AuthenticationError:
        return {
            "configured": False,
            "message": "Invalid Stripe API key"
        }
    except Exception as e:
        return {
            "configured": False,
            "message": f"Error: {str(e)}"
        }
