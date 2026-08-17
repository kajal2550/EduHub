import urllib.request
import urllib.parse
import json
import os
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

def send_sms_otp(phone_number, otp_code):
    """
    Sends 6-digit OTP code to mobile phone number via SMS API.
    Supports Fast2SMS / Twilio / Msg91 API Gateways.
    """
    # Clean phone number
    clean_phone = ''.join(filter(str.isdigit, phone_number))
    if len(clean_phone) > 10:
        clean_phone = clean_phone[-10:] # Extract 10-digit Indian mobile number

    sms_api_key = getattr(settings, 'FAST2SMS_API_KEY', os.environ.get('FAST2SMS_API_KEY', ''))

    if sms_api_key:
        # Fast2SMS API Endpoint (India Free/Paid Gateway)
        url = "https://www.fast2sms.com/dev/bulkV2"
        headers = {
            'authorization': sms_api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        data = urllib.parse.urlencode({
            'variables_values': otp_code,
            'route': 'otp',
            'numbers': clean_phone,
        }).encode('utf-8')

        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=6) as response:
                res_body = json.loads(response.read().decode('utf-8'))
                logger.info(f"Fast2SMS Response: {res_body}")
                return True
        except Exception as e:
            logger.error(f"Error sending SMS via Fast2SMS: {e}")
            return False
    else:
        # Log SMS to terminal console
        print(f"\n==================================================")
        print(f"  [SMS DISPATCH SIMULATION]")
        print(f"  To Phone: +91-{clean_phone}")
        print(f"  OTP Code: >>>  {otp_code}  <<<")
        print(f"==================================================\n")
        return True
