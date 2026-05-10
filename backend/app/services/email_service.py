from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import base64
from typing import Optional
import os
import json
from datetime import datetime


class EmailService:
    """Service for sending order confirmation and invoice emails using Gmail API."""

    def __init__(self):
        # Load OAuth2 credentials from token.json (in project root)
        # Go up 4 levels: services -> app -> backend -> project root
        token_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
            "token.json"
        )

        try:
            with open(token_path, 'r') as token_file:
                token_data = json.load(token_file)

            self.credentials = Credentials(
                token=token_data['token'],
                refresh_token=token_data['refresh_token'],
                token_uri=token_data['token_uri'],
                client_id=token_data['client_id'],
                client_secret=token_data['client_secret'],
                scopes=token_data['scopes']
            )

            self.service = build('gmail', 'v1', credentials=self.credentials)
            self.sender_email = token_data.get('account', 'noreply@bashartech.com')
            print("[SUCCESS] Gmail API initialized successfully")
        except Exception as e:
            print(f"[ERROR] Failed to initialize Gmail API: {e}")
            self.service = None
            self.sender_email = "noreply@bashartech.com"

        self.company_name = "Bashar Tech Store"

    def send_order_confirmation(
        self,
        customer_email: str,
        customer_name: str,
        order_number: str,
        total_amount: float,
        payment_method: str,
        order_items: list,
        shipping_address: dict
    ) -> bool:
        """
        Send order confirmation email with payment instructions.

        Args:
            customer_email: Customer's email address
            customer_name: Customer's full name
            order_number: Generated order number
            total_amount: Total order amount
            payment_method: Payment method (stripe/cod)
            order_items: List of order items
            shipping_address: Shipping address details

        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.service:
            print("[ERROR] Gmail API not initialized")
            return False

        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = f"Order Confirmation - {order_number}"
            message["From"] = self.sender_email
            message["To"] = customer_email

            # Create HTML content
            html_content = self._generate_order_confirmation_html(
                customer_name=customer_name,
                order_number=order_number,
                total_amount=total_amount,
                payment_method=payment_method,
                order_items=order_items,
                shipping_address=shipping_address
            )

            # Attach HTML content
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Send via Gmail API
            self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            print(f"[SUCCESS] Order confirmation email sent to {customer_email}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to send order confirmation email: {e}")
            return False

    def send_invoice_email(
        self,
        customer_email: str,
        customer_name: str,
        order_number: str,
        invoice_path: str
    ) -> bool:
        """
        Send invoice email with PDF attachment.

        Args:
            customer_email: Customer's email address
            customer_name: Customer's full name
            order_number: Order number
            invoice_path: Path to generated invoice PDF

        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.service:
            print("[ERROR] Gmail API not initialized")
            return False

        try:
            # Create message
            message = MIMEMultipart()
            message["Subject"] = f"Invoice for Order {order_number}"
            message["From"] = self.sender_email
            message["To"] = customer_email

            # Email body
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2563eb;">Payment Confirmed! 🎉</h2>
                    <p>Dear {customer_name},</p>
                    <p>Your payment has been successfully processed for order <strong>{order_number}</strong>.</p>
                    <p>Please find your invoice attached to this email.</p>
                    <p>Thank you for shopping with us!</p>
                    <hr style="border: 1px solid #e5e7eb; margin: 20px 0;">
                    <p style="color: #6b7280; font-size: 14px;">
                        {self.company_name}<br>
                        If you have any questions, please contact our support team.
                    </p>
                </div>
            </body>
            </html>
            """

            message.attach(MIMEText(body, "html"))

            # Attach invoice PDF
            with open(invoice_path, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())

            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= invoice_{order_number}.pdf"
            )
            message.attach(part)

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Send via Gmail API
            self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            print(f"[SUCCESS] Invoice email sent to {customer_email}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to send invoice email: {e}")
            return False

    def _generate_order_confirmation_html(
        self,
        customer_name: str,
        order_number: str,
        total_amount: float,
        payment_method: str,
        order_items: list,
        shipping_address: dict
    ) -> str:
        """Generate HTML content for order confirmation email."""

        # Generate items HTML
        items_html = ""
        for item in order_items:
            items_html += f"""
            <tr>
                <td style="padding: 10px; border-bottom: 1px solid #e5e7eb;">{item['name']}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e5e7eb; text-align: center;">{item['size']}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e5e7eb; text-align: center;">{item['quantity']}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e5e7eb; text-align: right;">${item['price']:.2f}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e5e7eb; text-align: right;">${item['subtotal']:.2f}</td>
            </tr>
            """

        # Payment instructions based on method
        payment_instructions = ""
        if payment_method.lower() == "stripe":
            payment_instructions = """
            <div style="background-color: #dbeafe; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #1e40af; margin-top: 0;">💳 Payment Instructions (Stripe)</h3>
                <p>Please complete your payment using the Stripe payment link:</p>
                <a href="#" style="display: inline-block; background-color: #2563eb; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin-top: 10px;">
                    Pay Now with Stripe
                </a>
                <p style="margin-top: 15px; font-size: 14px; color: #1e40af;">
                    Once payment is verified, you'll receive an invoice via email.
                </p>
            </div>
            """
        else:  # COD
            payment_instructions = """
            <div style="background-color: #dcfce7; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #166534; margin-top: 0;">💵 Cash on Delivery</h3>
                <p>You have selected Cash on Delivery. Please keep the exact amount ready:</p>
                <p style="font-size: 24px; font-weight: bold; color: #166534; margin: 10px 0;">
                    ${total_amount:.2f}
                </p>
                <p style="font-size: 14px; color: #166534;">
                    Payment will be collected upon delivery. Your invoice will be provided with the package.
                </p>
            </div>
            """

        # Shipping address HTML
        address_html = f"""
        <p style="margin: 5px 0;"><strong>{shipping_address.get('full_name', 'N/A')}</strong></p>
        <p style="margin: 5px 0;">{shipping_address.get('address_line1', 'N/A')}</p>
        {f"<p style='margin: 5px 0;'>{shipping_address.get('address_line2')}</p>" if shipping_address.get('address_line2') else ''}
        <p style="margin: 5px 0;">{shipping_address.get('city', 'N/A')}, {shipping_address.get('state', 'N/A')} {shipping_address.get('postal_code', 'N/A')}</p>
        <p style="margin: 5px 0;">{shipping_address.get('country', 'N/A')}</p>
        <p style="margin: 5px 0;">Phone: {shipping_address.get('phone', 'N/A')}</p>
        """

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; background-color: #f9fafb; padding: 20px;">
            <div style="max-width: 700px; margin: 0 auto; background-color: white; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); overflow: hidden;">
                <!-- Header -->
                <div style="background-color: #2563eb; color: white; padding: 30px; text-align: center;">
                    <h1 style="margin: 0; font-size: 28px;">Order Confirmed! 🎉</h1>
                    <p style="margin: 10px 0 0 0; font-size: 16px;">Thank you for your order</p>
                </div>

                <!-- Content -->
                <div style="padding: 30px;">
                    <p style="font-size: 16px;">Dear {customer_name},</p>
                    <p>Your order has been successfully placed! Here are your order details:</p>

                    <!-- Order Info -->
                    <div style="background-color: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                        <p style="margin: 5px 0;"><strong>Order Number:</strong> {order_number}</p>
                        <p style="margin: 5px 0;"><strong>Order Date:</strong> {datetime.now().strftime('%B %d, %Y')}</p>
                        <p style="margin: 5px 0;"><strong>Payment Method:</strong> {payment_method.upper()}</p>
                    </div>

                    <!-- Order Items -->
                    <h3 style="color: #1f2937; border-bottom: 2px solid #e5e7eb; padding-bottom: 10px;">Order Items</h3>
                    <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                        <thead>
                            <tr style="background-color: #f3f4f6;">
                                <th style="padding: 10px; text-align: left;">Product</th>
                                <th style="padding: 10px; text-align: center;">Size</th>
                                <th style="padding: 10px; text-align: center;">Qty</th>
                                <th style="padding: 10px; text-align: right;">Price</th>
                                <th style="padding: 10px; text-align: right;">Subtotal</th>
                            </tr>
                        </thead>
                        <tbody>
                            {items_html}
                        </tbody>
                        <tfoot>
                            <tr>
                                <td colspan="4" style="padding: 15px; text-align: right; font-weight: bold; font-size: 18px;">Total:</td>
                                <td style="padding: 15px; text-align: right; font-weight: bold; font-size: 18px; color: #2563eb;">${total_amount:.2f}</td>
                            </tr>
                        </tfoot>
                    </table>

                    <!-- Payment Instructions -->
                    {payment_instructions}

                    <!-- Shipping Address -->
                    <h3 style="color: #1f2937; border-bottom: 2px solid #e5e7eb; padding-bottom: 10px; margin-top: 30px;">Shipping Address</h3>
                    <div style="background-color: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                        {address_html}
                    </div>

                    <p style="margin-top: 30px;">If you have any questions about your order, please don't hesitate to contact us.</p>
                </div>

                <!-- Footer -->
                <div style="background-color: #f3f4f6; padding: 20px; text-align: center; border-top: 1px solid #e5e7eb;">
                    <p style="margin: 0; color: #6b7280; font-size: 14px;">{self.company_name}</p>
                    <p style="margin: 5px 0; color: #6b7280; font-size: 14px;">Thank you for shopping with us!</p>
                </div>
            </div>
        </body>
        </html>
        """

        return html


# Create global instance
email_service = EmailService()
