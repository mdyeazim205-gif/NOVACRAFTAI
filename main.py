import os
import requests
import urllib.parse
import telebot
from telebot import types
from flask import Flask
from threading import Thread

# ================== ফ্লাস্ক ওয়েব সার্ভার (Render এর জন্য) ==================
app = Flask('')

@app.route('/')
def home():
    return "NovaCraft AI is running 24/7!"

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_web_server)
    t.start()

# ================== কনফিগারেশন (Render Env থেকে রিড করবে) ==================
TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

BOT_NAME = "NOVACRAFT AI"
CREATOR = "মোহাম্মাদ ইয়ামিম ইসলাম"

bot = telebot.TeleBot(TOKEN)
user_languages = {}

LANGUAGE_NAMES = {
    'bn': 'Bengali (বাংলা)', 'en': 'English', 'hi': 'Hindi (हिन्दी)', 'ur': 'Urdu (اردو)', 'ar': 'Arabic (العربية)'
}

WELCOME_MESSAGES = {
    'bn': f"🌟 **{BOT_NAME}** এ স্বাগতম!\n\nতৈরি করেছেন: **{CREATOR}**\n\nনিচের মেনু থেকে অপশন বেছে নিন অথবা সরাসরি চ্যাট করুন 👇",
    'en': f"🌟 Welcome to **{BOT_NAME}**!\n\nCreated by: **{CREATOR}**\n\nChoose an option from the menu below 👇",
    'hi': f"🌟 **{BOT_NAME}** में आपका स्वागत है!\n\nनिर्माता: **{CREATOR}**\n\nनीचे दिए गए मेनू से एक विकल्प चुनें 👇",
    'ur': f"🌟 **{BOT_NAME}** में खुशomedid!\n\nبناया गया है بذریعہ: **{CREATOR}**\n\nनीचे दिए गए मینو से آپشن منتخب کریں 👇",
    'ar': f"🌟 مرحبا بك في **{BOT_NAME}**!\n\nتم التطوير بواسطة: **{CREATOR}**\n\nاختر أحد الخيارات من القائمة أدناه 👇"
}

def main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📐 অঙ্ক & জ্যামিতি", callback_data="math"),
        types.InlineKeyboardButton("💻 কোডিং হেল্প", callback_data="coding"),
        types.InlineKeyboardButton("🖼️ Text to Photo", callback_data="photo"),
        types.InlineKeyboardButton("🎥 Text to Video", callback_data="video"),
        types.InlineKeyboardButton("💬 AI চ্যাট স্বাধীনভাবে", callback_data="chat")
    )
    markup.add(
        types.InlineKeyboardButton("🇧🇩 বাংলা", callback_data="lang_bn"),
        types.InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")
    )
    return markup

def call_gemini_official(prompt, system_instruction, lang_name):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {'Content-Type': 'application/json'}
        full_instruction = f"Your name is NovaCraft AI, created by Md Yamim Islam. Always respond strictly in {lang_name}. Instruction: {system_instruction}"
        
        payload = {
            "contents": [{"parts": [{"text": f"System Context: {full_instruction}\n\nUser Question: {prompt}"}]}]
        }
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text']
        return "⚠️ জেমিনি এপিআই রেসপন্স করতে পারছে না। অনুগ্রহ করে একটু পর আবার চেষ্টা করুন।"
    except Exception:
        return "⚠️ কানেকশন সমস্যা হয়েছে। দয়া করে আবার মেসেজটি পাঠান।"

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    lang = user_languages.get(user_id, 'bn')
    bot.reply_to(message, WELCOME_MESSAGES[lang], reply_markup=main_menu(), parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    user_id = call.from_user.id
    if call.data.startswith("lang_"):
        selected_lang = call.data.split("_")[1]
        user_languages[user_id] = selected_lang
        bot.answer_callback_query(call.id, f"Language: {LANGUAGE_NAMES[selected_lang]}")
        bot.edit_message_text(WELCOME_MESSAGES[selected_lang], call.message.chat.id, call.message.message_id, reply_markup=main_menu(), parse_mode="Markdown")
        return

    bot.answer_callback_query(call.id)
    if call.data == "math":
        bot.send_message(call.message.chat.id, "📐 **অঙ্ক ও জ্যামিতি ইঞ্জিন**\nযেকোনো সমীকরণ বা অংকের প্রশ্ন মেসেজে লিখুন।")
    elif call.data == "coding":
        bot.send_message(call.message.chat.id, "💻 **কোডিং টিউটর**\nPython, JS, HTML বা যেকোনো কোড তৈরি বা বাগ ফিক্স করতে আপনার প্রশ্নটি লিখুন।")
    elif call.data == "photo":
        bot.send_message(call.message.chat.id, "🖼️ **Text to Photo**\nছবি তৈরি করতে চাইলে মেসেজে 'ছবি' বা 'image' লিখে আপনার প্রম্পটটি লিখুন।")
    elif call.data == "video":
        bot.send_message(call.message.chat.id, "🎥 **Text to Video**\nভিডিও ক্লিপ তৈরি করতে মেসেজে 'ভিডিও' বা 'video' শব্দটি সহ আপনার আইডিয়াটি লিখুন।")
    elif call.data == "chat":
        bot.send_message(call.message.chat.id, "💬 **AI চ্যাট মোড সচল**। এখন আপনি যেকোনো প্রশ্ন করতে পারেন।")

@bot.message_handler(func=lambda message: True)
def ai_response(message):
    user_text = message.text
    user_text_lower = user_text.lower()
    user_id = message.from_user.id
    lang_code = user_languages.get(user_id, 'bn')
    full_lang = LANGUAGE_NAMES.get(lang_code, 'Bengali (বাংলা)')
    
    if any(t in user_text_lower for t in ['image', 'ছবি', 'ইমেজ', 'picture', 'photo']):
        bot.send_message(message.chat.id, "🎨 NovaCraft AI আপনার ছবি তৈরি করছে...")
        try:
            encoded = urllib.parse.quote(user_text)
            image_url = f"https://image.pollinations.ai/p/{encoded}?width=1024&height=1024&nologo=true&safe=false"
            bot.send_photo(message.chat.id, image_url, reply_to_message_id=message.message_id)
        except Exception:
            bot.reply_to(message, "দুঃখিত, এই মুহূর্তে ইমেজ সার্ভারে সমস্যা হচ্ছে।")
        return

    if any(t in user_text_lower for t in ['video', 'ভিডিও', 'clip']):
        bot.send_message(message.chat.id, "🎥 NovaCraft AI আপনার ভিডিও ক্লিপটি তৈরি করছে...")
        try:
            encoded = urllib.parse.quote(user_text)
            video_url = f"https://image.pollinations.ai/p/video/{encoded}?duration=6&width=1024&height=576"
            bot.send_video(message.chat.id, video_url, reply_to_message_id=message.message_id)
        except Exception:
            bot.reply_to(message, "দুঃখিত, ভিডিও তৈরিতে সমস্যা হয়েছে।")
        return

    bot.send_chat_action(message.chat.id, 'typing')
    if any(word in user_text_lower for word in ["+", "-", "*", "/", "x", "যোগ", "বিয়োগ", "গুণ", "ভাগ", "সমীকরণ", "math", "অঙ্ক"]):
        system_instruction = "You are a world-class mathematics expert. Solve the expression step-by-step perfectly."
    elif any(word in user_text_lower for word in ["code", "কোড", "python", "javascript", "html", "css", "programming"]):
        system_instruction = "You are an expert programming mentor. Provide clean code blocks."
    else:
        system_instruction = "You are an advanced AI assistant. Reply helpfully, smartly, and naturally."

    ai_final_response = call_gemini_official(user_text, system_instruction, full_lang)
    bot.reply_to(message, ai_final_response)

if __name__ == '__main__':
    keep_alive()
    print("🚀 NovaCraft AI Web Server + Bot Starting...")
    bot.infinity_polling()
