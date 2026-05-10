from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime
import os
 

class InvoiceService:
    """Service for generating PDF invoices."""

    def __init__(self):
        self.company_name = "BAshar Tech  Store"
        self.company_address = "123 Business Street, City, State 12345"
        self.company_phone = "+1 (555) 123-4567"
        self.company_email = "support@bashartech.com"
        self.invoice_dir = "invoices"

        # Create invoices directory if it doesn't exist
        os.makedirs(self.invoice_dir, exist_ok=True)

    def generate_invoice(
        self,
        order_number: str,
        customer_name: str,
        customer_email: str,
        shipping_address: dict,
        order_items: list,
        total_amount: float,
        payment_method: str,
        order_date: datetime
    ) -> str:
        """
        Generate a PDF invoice for an order.

        Args:
            order_number: Order number
            customer_name: Customer's full name
            customer_email: Customer's email
            shipping_address: Shipping address dictionary
            order_items: List of order items with details
            total_amount: Total order amount
            payment_method: Payment method used
            order_date: Order creation date

        Returns:
            Path to generated invoice PDF
        """ 
        # Generate filename
        filename = f"invoice_{order_number}.pdf"
        filepath = os.path.join(self.invoice_dir, filename)

        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=30,
            alignment=TA_CENTER
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=12,
            spaceBefore=20
        )

        # Title
        story.append(Paragraph("INVOICE", title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Company and Invoice Info Table
        info_data = [
            [
                Paragraph(f"<b>{self.company_name}</b><br/>{self.company_address}<br/>{self.company_phone}<br/>{self.company_email}", styles['Normal']),
                Paragraph(f"<b>Invoice Number:</b> {order_number}<br/><b>Invoice Date:</b> {datetime.now().strftime('%B %d, %Y')}<br/><b>Order Date:</b> {order_date.strftime('%B %d, %Y')}<br/><b>Payment Method:</b> {payment_method.upper()}", styles['Normal'])
            ]
        ]

        info_table = Table(info_data, colWidths=[3.5 * inch, 3.5 * inch])
        info_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.3 * inch))

        # Bill To Section
        story.append(Paragraph("Bill To:", heading_style))

        address_line2 = f"<br/>{shipping_address.get('address_line2', '')}" if shipping_address.get('address_line2') else ""
        bill_to_text = f"""
        <b>{customer_name}</b><br/>
        {customer_email}<br/>
        {shipping_address.get('address_line1', 'N/A')}{address_line2}<br/>
        {shipping_address.get('city', 'N/A')}, {shipping_address.get('state', 'N/A')} {shipping_address.get('postal_code', 'N/A')}<br/>
        {shipping_address.get('country', 'N/A')}<br/>
        Phone: {shipping_address.get('phone', 'N/A')}
        """
        story.append(Paragraph(bill_to_text, styles['Normal']))
        story.append(Spacer(1, 0.3 * inch))

        # Order Items Table
        story.append(Paragraph("Order Details:", heading_style))

        # Table header
        items_data = [
            ['Product', 'Size', 'Quantity', 'Unit Price', 'Subtotal']
        ]

        # Add items
        for item in order_items:
            items_data.append([
                item['name'],
                item['size'],
                str(item['quantity']),
                f"${item['price']:.2f}",
                f"${item['subtotal']:.2f}"
            ])

        # Add total row
        items_data.append(['', '', '', 'Total:', f"${total_amount:.2f}"])

        # Create table
        items_table = Table(items_data, colWidths=[2.5 * inch, 0.8 * inch, 1 * inch, 1.2 * inch, 1.2 * inch])
        items_table.setStyle(TableStyle([
            # Header style
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),

            # Body style
            ('ALIGN', (2, 1), (2, -2), 'CENTER'),
            ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -2), 10),
            ('GRID', (0, 0), (-1, -2), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f3f4f6')]),

            # Total row style
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dbeafe')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
            ('ALIGN', (3, -1), (-1, -1), 'RIGHT'),
            ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#2563eb')),
            ('TOPPADDING', (0, -1), (-1, -1), 12),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 12),
        ]))

        story.append(items_table)
        story.append(Spacer(1, 0.5 * inch))

        # Footer
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.grey,
            alignment=TA_CENTER
        )

        story.append(Spacer(1, 0.5 * inch))
        story.append(Paragraph("Thank you for your business!", footer_style))
        story.append(Paragraph(f"For questions about this invoice, contact {self.company_email}", footer_style))

        # Build PDF
        doc.build(story)

        print(f"[SUCCESS] Invoice generated: {filepath}")
        return filepath


# Create global instance
invoice_service = InvoiceService()
