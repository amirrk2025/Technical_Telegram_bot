from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes
from openai import OpenAI
import os

# تنظیم توکن ربات تلگرام
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '7882103958:AAF51k6ZXVtBuutMMadJ69fPfzU-X6bfhu8')

# تنظیم API Key و Base URL برای OpenAI
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'tpsg-vfV0viXWuXJrd8OnwNF9c7XfNxiyO4f')
OPENAI_BASE_URL = 'https://api.metisai.ir/openai/v1'

# ایجاد کلاینت OpenAI
client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

# مسیر فایل‌های متنی
RULES_FILE_PATH = 'rules.txt'  # برای مشکلات لاجستیکی
LAWS_FILE_PATH = 'Rules1.txt'  # برای قوانین و مقررات

# دسته‌بندی مشکلات لاجستیکی
LOGISTIC_ISSUES = {
    'system': ['سیستم لاگین', 'سیستم آپلود', 'سیستم دانلود', 'سیستم پرداخت','سیستم ارسال تکلیف', 'سیستم نمره‌دهی'],
    'zoom': ['اتصال به Zoom', 'مشکلات صدا در Zoom', 'مشکلات تصویر در Zoom', 'اتصال به جلسه', 'اشتراک‌گذاری صفحه'],
    'google': ['Google Drive', 'Google Docs', 'Google Classroom', 'Google Meet', 'حساب Google'],
    'webcam': ['وب‌کم روشن نمی‌شود', 'کیفیت پایین تصویر', 'وب‌کم شناسایی نمی‌شود', 'مشکلات نور'],
    'email': ['ارسال ایمیل', 'دریافت ایمیل', 'تنظیمات ایمیل', 'مشکلات SMTP'],
    'telegram': ['اتصال به ربات', 'دریافت نوتیفیکیشن', 'مشکلات گروه‌ها'],
    'internet': ['اتصال به اینترنت', 'سرعت پایین', 'قطع و وصل شدن'],
    'github': ['اتصال به GitHub', 'آپلود پروژه', 'دانلود پروژه'],
    'linkedin': ['پروفایل LinkedIn', 'اتصال به شبکه'],
    'هیچکدام' : ['سوال خود را تایپ کنید.']
}


# تابع /start برای خوشامدگویی و نمایش دکمه‌ها
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [
        [InlineKeyboardButton("📋 قوانین و مقررات", callback_data='laws')],
        [InlineKeyboardButton("⚙ مشکلات لاجستیکی", callback_data='faq')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text('سلام! به روبیکمپ خوش آمدید. لطفا یک گزینه را انتخاب کنید:',
                                    reply_markup=reply_markup)


# تابع خواندن فایل متنی
def read_file(file_path: str) -> str:
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        return f"فایل {file_path} یافت نشد."
    except Exception as e:
        return f"خطا در خواندن فایل {file_path}: {e}"


# تابع جستجوی هوشمند با استفاده از OpenAI
async def search_with_ai(query: str, content: str, context_type: str) -> str:
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"شما یک دستیار هوشمند هستید که باید به سوالات کاربر در مورد {context_type} پاسخ دهید. "
                        "پاسخ‌ها باید ساده، گام‌به‌گام و کاربرپسند باشند. "
                        "از متن زیر به‌عنوان مرجع استفاده کنید و اگر سوال کاربر مشابه یا نزدیک به محتوای موجود است، "
                        "پاسخ مرتبط ارائه دهید. اگر سوال دقیقاً مطابقت ندارد، نزدیک‌ترین موضوع را پیدا کنید و راهنمایی کنید."
                    )
                },
                {
                    "role": "user",
                    "content": f"محتوای مرجع:\n{content}\n\nسوال کاربر: {query}"
                },
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"خطا در ارتباط با OpenAI: {e}"


# تابع نمایش منوی مشکلات لاجستیکی
async def show_logistic_categories(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    keyboard = []
    for category in LOGISTIC_ISSUES.keys():
        keyboard.append([InlineKeyboardButton(category.capitalize(), callback_data=f'logistic_{category}')])

    keyboard.append([InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data='back_to_main')])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        text="لطفا دسته‌بندی مشکل خود را انتخاب کنید:",
        reply_markup=reply_markup
    )


# تابع نمایش مشکلات خاص هر دسته‌بندی
async def show_specific_issues(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    category = query.data.split('_')[1]
    issues = LOGISTIC_ISSUES.get(category, [])

    keyboard = []
    for issue in issues:
        keyboard.append([InlineKeyboardButton(issue, callback_data=f'issue_{category}_{issues.index(issue)}')])

    keyboard.append([InlineKeyboardButton("🔙 بازگشت به دسته‌بندی‌ها", callback_data='faq')])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        text=f"مشکلات مربوط به {category.capitalize()}:\nلطفا مشکل دقیق خود را انتخاب کنید:",
        reply_markup=reply_markup
    )


# تابع پردازش انتخاب مشکل خاص
async def handle_specific_issue(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    _, category, index = query.data.split('_')
    issue = LOGISTIC_ISSUES[category][int(index)]

    context.user_data['current_issue'] = issue
    context.user_data['waiting_for_question'] = True
    context.user_data['context_type'] = 'faq'

    await query.edit_message_text(
        text=f"شما مشکل '{issue}' را انتخاب کرده‌اید. لطفا توضیحات بیشتر درباره مشکل خود را بنویسید:"
    )


# تابع پردازش انتخاب کاربر از دکمه‌ها
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == 'laws':
        await query.edit_message_text(text="لطفا سوال خود را در مورد قوانین و مقررات بپرسید:")
        context.user_data['waiting_for_question'] = True
        context.user_data['context_type'] = 'laws'
    elif query.data == 'faq':
        await show_logistic_categories(update, context)
    elif query.data.startswith('logistic_'):
        await show_specific_issues(update, context)
    elif query.data.startswith('issue_'):
        await handle_specific_issue(update, context)
    elif query.data == 'back_to_main':
        await start(update, context)


# تابع پردازش پیام‌های کاربر
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text

    if context.user_data.get('waiting_for_question', False):
        # انتخاب فایل مناسب بر اساس نوع سوال
        context_type = context.user_data.get('context_type', 'faq')
        file_path = LAWS_FILE_PATH if context_type == 'laws' else RULES_FILE_PATH
        content = read_file(file_path)

        if content.startswith("خطا") or content == f"فایل {file_path} یافت نشد.":
            await update.message.reply_text(content)
            return

        # اگر مشکل لاجستیکی است، سوال کاربر را با مشکل انتخاب شده ترکیب می‌کنیم
        if context_type == 'faq' and 'current_issue' in context.user_data:
            user_message = f"{context.user_data['current_issue']}: {user_message}"

        # جستجوی هوشمند با استفاده از OpenAI
        context_label = "قوانین و مقررات" if context_type == 'laws' else "مشکلات لاجستیکی"
        bot_response = await search_with_ai(user_message, content, context_label)
        await update.message.reply_text(bot_response)

        # نمایش دوباره منوی اصلی
        keyboard = [
            [InlineKeyboardButton("📋 قوانین و مقررات", callback_data='laws')],
            [InlineKeyboardButton("⚙ مشکلات لاجستیکی", callback_data='faq')],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text("آیا سوال دیگری دارید؟", reply_markup=reply_markup)

        # پاک کردن وضعیت کاربر
        context.user_data['waiting_for_question'] = False
        context.user_data['context_type'] = None
        if 'current_issue' in context.user_data:
            del context.user_data['current_issue']
    else:
        await update.message.reply_text("لطفا از دکمه‌های منو استفاده کنید.")


# راه‌اندازی بات تلگرام
def main() -> None:
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("ربات در حال اجراست...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()