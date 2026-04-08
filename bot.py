import os
import telebot
import requests
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# Get bot token from environment variable
BOT_TOKEN = os.environ.get('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)

def check_flipkart(num):
    """Check if phone number is registered on Flipkart"""
    try:
        # Add +91 prefix if not present
        if not num.startswith('+91'):
            num = "+91" + num
        
        url = "https://1.rome.api.flipkart.com:443/api/6/user/signup/status"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/117.0",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.5",
            "Content-Type": "application/json",
            "Referer": "https://www.flipkart.com/",
            "X-User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/117.0 FKUA/website/42/website/Desktop",
            "Origin": "https://www.flipkart.com",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-site"
        }
        payload = {
            "loginId": [num],
            "supportAllStates": True
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        json_data = response.json()
        
        status = json_data['RESPONSE']['userDetails'][num]
        
        if status == "VERIFIED":
            return True, "✅ Registered"
        elif status == "GUEST":
            return False, "❌ Not Registered"
        else:
            return False, f"⚠️ Unknown Status: {status}"
            
    except KeyError:
        return None, "⚠️ Invalid response from Flipkart"
    except requests.exceptions.RequestException as e:
        return None, f"⚠️ Network error: {str(e)}"
    except Exception as e:
        return None, f"⚠️ Error: {str(e)}"

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = """
👋 **Welcome to Flipkart Number Checker Bot!** 
🔍 **How to use:** Send a 10-digit Indian phone number to check if it's registered on Flipkart.

📝 **Examples:** • `9876543210`
• `+919876543210`

⚡ **Commands:** /start - Show this message
/check <number> - Check a number
/help - Show help

💡 Just send the number directly!
    """
    bot.reply_to(message, welcome_text, parse_mode='Markdown')

@bot.message_handler(commands=['check'])
def check_command(message):
    try:
        # Extract number from command
        number = message.text.split(maxsplit=1)[1].strip()
        process_number(message, number)
    except IndexError:
        bot.reply_to(message, "❌ Please provide a phone number.\n\nExample: `/check 9876543210`", parse_mode='Markdown')

@bot.message_handler(func=lambda message: True)
def process_message(message):
    number = message.text.strip()
    process_number(message, number)

def process_number(message, number):
    # Remove common formatting
    clean_number = number.replace('+91', '').replace('-', '').replace(' ', '')
    
    # Validate number
    if not clean_number.isdigit():
        bot.reply_to(message, "❌ Please send a valid phone number (digits only)")
        return
    
    if len(clean_number) != 10:
        bot.reply_to(message, "❌ Please send a 10-digit Indian phone number")
        return
    
    # Send processing message
    processing_msg = bot.reply_to(message, "🔍 Checking number on Flipkart...")
    
    # Check number
    is_registered, status_msg = check_flipkart(clean_number)
    
    # Prepare response
    response = f"""
📱 **Number:** +91{clean_number}
🏪 **Flipkart Status:** {status_msg}
    """
    
    bot.edit_message_text(response, message.chat.id, processing_msg.message_id, parse_mode='Markdown')

# Webhook configuration for Railway
@bot.message_handler(func=lambda message: True, content_types=['text'])
def handle_all_messages(message):
    pass

if __name__ == '__main__':
    print("🤖 Bot started successfully!")
    print(f"🔑 Bot username: @{bot.get_me().username}")
    
    # Use polling for reliable 24/7 operation
    bot.infinity_polling(timeout=60, long_polling_timeout=60)