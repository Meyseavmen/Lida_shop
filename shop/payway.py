import hashlib
import hmac
import base64
import os
import json
import requests
from django.conf import settings
from datetime import datetime

# ==========================================
# ABA PayWay Configuration (Official Sandbox)
# ==========================================
# Merchant Portal: https://sandbox.payway.com.kh/transactions
ABA_PAYWAY_MERCHANT_ID = os.environ.get('ABA_PAYWAY_MERCHANT_ID', 'ec424751')
ABA_PAYWAY_API_KEY = os.environ.get('ABA_PAYWAY_API_KEY', '7606550974f26048d08779603099955e')

# Official Sandbox API Base
ABA_PAYWAY_BASE_URL = os.environ.get('ABA_PAYWAY_BASE_URL', 'https://checkout-sandbox.payway.com.kh/api/payment-gateway/v1/payments')

# Specific Endpoints
ABA_PAYWAY_QR_URL = f"{ABA_PAYWAY_BASE_URL}/generate-qr"
ABA_PAYWAY_CHECK_URL = f"{ABA_PAYWAY_BASE_URL}/check-transaction"
# Payment Link Endpoint
ABA_PAYWAY_LINK_URL = "https://checkout-sandbox.payway.com.kh/api/merchant-portal/merchant-access/payment-link/create"

def get_aba_hash(data_str):
    """
    Generates the HMAC-SHA512 hash as required by ABA PayWay.
    Result is Base64 encoded.
    """
    return base64.b64encode(hmac.new(
        ABA_PAYWAY_API_KEY.encode('utf-8'),
        data_str.encode('utf-8'),
        hashlib.sha512
    ).digest()).decode('utf-8')

def generate_aba_qr(order):
    """
    Calls ABA PayWay 'generate-qr' API with numeric tran_id and strict hash.
    """
    req_time = datetime.now().strftime('%Y%m%d%H%M%S')
    
    # Use numeric-only transaction ID for maximum sandbox compatibility
    if not order.transaction_id or not order.transaction_id.isdigit():
        order.transaction_id = f"{order.id}{req_time[-6:]}"
        order.save()
    
    tran_id = order.transaction_id
    amount = f"{order.total_price:.2f}"
    
    # Simple item for hash stability
    items_list = [{'name': 'Check Lida Shop Purchase', 'quantity': '1', 'price': amount}]
    items_json = json.dumps(items_list, separators=(',', ':'))
    items_base64 = base64.b64encode(items_json.encode('utf-8')).decode('utf-8')
    
    # API Parameters (Strict Order for Hash)
    currency = 'USD'
    payment_option = 'abapay_khqr'
    callback_url = '' 
    return_deeplink = ''
    custom_fields = ''
    return_params = ''
    payout = ''
    lifetime = 15 
    qr_image_template = 'template3_color'
    
    # Hash formula: req_time + merchant_id + tran_id + amount + items + currency + 
    # payment_option + callback_url + return_deeplink + custom_fields + 
    # return_params + payout + lifetime + qr_image_template
    hash_str = (req_time + ABA_PAYWAY_MERCHANT_ID + tran_id + amount + items_base64 + 
                currency + payment_option + callback_url + return_deeplink + 
                custom_fields + return_params + payout + str(lifetime) + qr_image_template)
    
    secure_hash = get_aba_hash(hash_str)
    
    payload = {
        'req_time': req_time,
        'merchant_id': ABA_PAYWAY_MERCHANT_ID,
        'tran_id': tran_id,
        'amount': amount,
        'items': items_base64,
        'hash': secure_hash,
        'first_name': 'Check Lida',
        'last_name': 'Shop',
        'email': order.email or 'shop@checklidashop.com',
        'phone': '012345678',
        'purchase_type': 'purchase',
        'payment_option': payment_option,
        'currency': currency,
        'callback_url': callback_url,
        'return_deeplink': return_deeplink,
        'custom_fields': custom_fields,
        'return_params': return_params,
        'payout': payout,
        'lifetime': lifetime,
        'qr_image_template': qr_image_template,
    }
    
    try:
        headers = {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}
        response = requests.post(ABA_PAYWAY_QR_URL, json=payload, headers=headers, timeout=15)
        
        result = response.json()
        if result.get('status', {}).get('code') == '00' or result.get('status') == 0:
            return {'success': True, 'qr_image': result.get('qr_image'), 'qr_string': result.get('qr_string')}
        else:
            msg = result.get('status', {}).get('message') or result.get('description') or 'Invalid Data'
            return {'success': False, 'error': msg}
            
    except Exception as e:
        return {'success': False, 'error': f'Connection Error'}

def check_aba_transaction(order):
    """
    Verifies the transaction status directly with ABA PayWay API.
    """
    req_time = datetime.now().strftime('%Y%m%d%H%M%S')
    tran_id = order.transaction_id
    
    if not tran_id:
        return {'status': -1, 'description': 'No transaction ID found'}
    
    # Hash for check-transaction: req_time + merchant_id + tran_id
    hash_str = req_time + ABA_PAYWAY_MERCHANT_ID + tran_id
    secure_hash = get_aba_hash(hash_str)
    
    payload = {
        'req_time': req_time,
        'merchant_id': ABA_PAYWAY_MERCHANT_ID,
        'tran_id': tran_id,
        'hash': secure_hash
    }
    
    try:
        response = requests.post(ABA_PAYWAY_CHECK_URL, json=payload, timeout=10)
        result = response.json()
        
        # Status 0 = Approved
        api_status = result.get('status')
        return {
            'is_paid': api_status == 0,
            'status': api_status,
            'description': result.get('description', 'Checked')
        }
    except Exception as e:
        return {'is_paid': False, 'status': -1, 'description': str(e)}

# ==========================================
# Telegram Notifications
# ==========================================
def send_telegram_alert(order):
    """
    Sends a professional notification to Telegram when an order is paid.
    """
    bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
    chat_id = os.environ.get('TELEGRAM_CHAT_ID')
    
    if not bot_token or not chat_id:
        return
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    message = (
        f"🌟 <b>NEW PAYMENT RECEIVED</b> 🌟\n\n"
        f"<b>ORDER:</b> #{order.id}\n"
        f"<b>TOTAL:</b> ${order.total_price}\n"
        f"<b>CUSTOMER:</b> {order.full_name}\n"
        f"<b>TRANSACTION:</b> <code>{order.transaction_id}</code>\n\n"
        f"<b>ITEMS:</b>\n" + 
        "\n".join([f"• {i.product_name} (x{i.quantity})" for i in order.items.all()]) +
        f"\n\n<b>SHIPPING:</b>\n{order.address}, {order.city}"
    )
    
    try:
        requests.post(url, json={"chat_id": chat_id, "text": message, "parse_mode": "HTML"}, timeout=5)
    except:
        pass
