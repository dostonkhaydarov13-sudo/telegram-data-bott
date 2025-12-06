import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from sqlalchemy import or_
from database import get_db, init_db
from models import Person

BOT_TOKEN = '8337836574:AAGHDY3MwpjnfTFrpQSSbmzSF4vAAHK5Y2E'


def search_person(query_text):
    parts = query_text.strip().split()

    with get_db() as db:
        q = db.query(Person)

        if len(parts) >= 2:
            first = parts[0].upper()
            last = parts[1].upper()
            results = q.filter(
                Person.first_name.ilike(f"%{first}%"),
                Person.last_name.ilike(f"%{last}%")).limit(5).all()
        elif len(parts) == 1:
            term = parts[0].upper()
            results = q.filter(
                or_(Person.first_name.ilike(f"%{term}%"),
                    Person.last_name.ilike(f"%{term}%"),
                    Person.phone.ilike(f"%{term}%"),
                    Person.ssn.ilike(f"%{term}%"),
                    Person.address.ilike(f"%{term}%"))).limit(5).all()
        else:
            results = []

        result_data = []
        for p in results:
            result_data.append({
                'name':
                f"{p.first_name} {p.middle_initial} {p.last_name}".strip(),
                'address':
                p.address,
                'city':
                p.city,
                'county':
                p.county,
                'state':
                p.state,
                'zip':
                p.zip_code,
                'phone':
                p.phone,
                'dob':
                p.dob,
                'ssn':
                p.ssn,
                'aka1':
                p.aka1,
                'aka2':
                p.aka2,
            })

        return result_data


def format_dob(dob_str):
    if len(dob_str) == 8:
        return f"{dob_str[4:6]}/{dob_str[6:8]}/{dob_str[:4]}"
    return dob_str


def format_ssn(ssn_str):
    if len(ssn_str) == 9:
        return f"{ssn_str[:3]}-{ssn_str[3:5]}-{ssn_str[5:]}"
    return ssn_str


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO)
logger = logging.getLogger(__name__)


def full_menu_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("────── BASIC LOOKUPS ──────",
                                 callback_data='ignore')
        ],
        [
            InlineKeyboardButton("🔐 SSN $4.00", callback_data='service_ssn'),
            InlineKeyboardButton("🔐 SSN & DOB $5.00",
                                 callback_data='service_ssn_dob')
        ],
        [
            InlineKeyboardButton("🔐 SSN & DL $6.00",
                                 callback_data='service_ssn_dl'),
            InlineKeyboardButton("🔐 SSN DL & DOB $7.00",
                                 callback_data='service_ssn_dl_dob')
        ],
        [
            InlineKeyboardButton("🚗 DL $5.00", callback_data='service_dl'),
            InlineKeyboardButton("🚗 DL2 $6.00", callback_data='service_dl2'),
            InlineKeyboardButton("🚗 ADL $10.00", callback_data='service_adl')
        ],
        [
            InlineKeyboardButton("🎂 DOB $5.00", callback_data='service_dob'),
            InlineKeyboardButton("🏢 EIN $5.00", callback_data='service_ein'),
            InlineKeyboardButton("👤 PL $5.00", callback_data='service_pl')
        ],
        [
            InlineKeyboardButton("📞 Phone $5.00",
                                 callback_data='service_phone'),
            InlineKeyboardButton("📄 Credit Score $3.00",
                                 callback_data='service_credit')
        ],
        [
            InlineKeyboardButton("────── REVERSE LOOKUPS ──────",
                                 callback_data='ignore')
        ],
        [
            InlineKeyboardButton("📞 Phone $5.00",
                                 callback_data='service_rev_phone'),
            InlineKeyboardButton("🏠 Address $5.00",
                                 callback_data='service_rev_address'),
            InlineKeyboardButton("📧 Mail $5.00",
                                 callback_data='service_rev_mail')
        ],
        [
            InlineKeyboardButton("🚗 DL $5.00", callback_data='service_rev_dl'),
            InlineKeyboardButton("⚪ SSN $5.00",
                                 callback_data='service_rev_ssn')
        ],
        [
            InlineKeyboardButton("────── PREMIUM LOOKUPS ──────",
                                 callback_data='ignore')
        ],
        [
            InlineKeyboardButton("⭐ TLO $15.00",
                                 callback_data='service_prem_tlo'),
            InlineKeyboardButton("💎 TLO2 $25.00",
                                 callback_data='service_prem_tlo2'),
            InlineKeyboardButton("🚗 MVR $50.00",
                                 callback_data='service_prem_mvr')
        ],
        [
            InlineKeyboardButton("🚗 VIN $15.00",
                                 callback_data='service_prem_vin'),
            InlineKeyboardButton("🚗 LP $15.00",
                                 callback_data='service_prem_lp')
        ],
        [
            InlineKeyboardButton("📋 Issue/Exp $20.00",
                                 callback_data='service_prem_issue_exp'),
            InlineKeyboardButton("🏆 DEA $10.00",
                                 callback_data='service_prem_dea')
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def start_search_keyboard():
    keyboard = [[
        InlineKeyboardButton("✨ Start Search ✨", callback_data='start_search')
    ]]
    return InlineKeyboardMarkup(keyboard)


def get_header_text():
    return ("🔍 Search Services Available\n\n"
            "💎 Select the type of search you need below\n"
            "✨ Custom pricing may apply to your account")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    first_name = user.first_name if user.first_name else "User"

    welcome_text = f"🌐 Welcome {first_name}! You may select an option below to get started."
    await update.message.reply_text(welcome_text,
                                    reply_markup=start_search_keyboard())


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    user_id = query.from_user.id
    logger.info(f"User {user_id} selected: {data}")

    if data == 'ignore':
        return

    if data == 'start_search':
        await query.edit_message_text(get_header_text(),
                                      reply_markup=full_menu_keyboard())
        return

    if data == 'menu_main':
        user = query.from_user
        first_name = user.first_name if user.first_name else "User"
        welcome_text = f"🌐 Welcome {first_name}! You may select an option below to get started."
        await query.edit_message_text(welcome_text,
                                      reply_markup=start_search_keyboard())
        return

    if data.startswith('service_'):
        context.user_data['selected_service'] = data

        service_prices = {
            'service_ssn': ('🔐 SSN', '$4.00'),
            'service_ssn_dob': ('🔐 SSN & DOB', '$5.00'),
            'service_ssn_dl': ('🔐 SSN & DL', '$6.00'),
            'service_ssn_dl_dob': ('🔐 SSN DL & DOB', '$7.00'),
            'service_dl': ('🚗 DL', '$5.00'),
            'service_dl2': ('🚗 DL2', '$6.00'),
            'service_adl': ('🚗 ADL', '$10.00'),
            'service_dob': ('🎂 DOB', '$5.00'),
            'service_ein': ('🏢 EIN', '$5.00'),
            'service_pl': ('👤 PL', '$5.00'),
            'service_phone': ('📞 Phone', '$5.00'),
            'service_credit': ('📄 Credit Score', '$3.00'),
            'service_rev_phone': ('📞 Reverse Phone', '$5.00'),
            'service_rev_address': ('🏠 Reverse Address', '$5.00'),
            'service_rev_mail': ('📧 Reverse Mail', '$5.00'),
            'service_rev_dl': ('🚗 Reverse DL', '$5.00'),
            'service_rev_ssn': ('⚪ Reverse SSN', '$5.00'),
            'service_prem_tlo': ('⭐ TLO', '$15.00'),
            'service_prem_tlo2': ('💎 TLO2', '$25.00'),
            'service_prem_mvr': ('🚗 MVR', '$50.00'),
            'service_prem_vin': ('🚗 VIN', '$15.00'),
            'service_prem_lp': ('🚗 LP', '$15.00'),
            'service_prem_issue_exp': ('📋 Issue/Exp', '$20.00'),
            'service_prem_dea': ('🏆 DEA', '$10.00'),
        }

        service_info = service_prices.get(data, ('Unknown', '$0.00'))
        service_name = service_info[0]
        service_price = service_info[1]

        if 'dob' in data.lower():
            format_text = (f"📝 **Please enter your {service_name} query**\n\n"
                           f"💰 Cost: **{service_price}**\n\n"
                           "📋 Format Example:\n"
                           "```\n"
                           "John Doe\n"
                           "123 Main St\n"
                           "Los Angeles\n"
                           "99801\n"
                           "```\n\n"
                           "⌨️ *Type your query below to proceed*")
        else:
            format_text = (f"📝 **{service_name} Search**\n\n"
                           f"💰 Cost: **{service_price}**\n\n"
                           "📋 Please enter your search query below.\n"
                           "Format: Full Name and/or Address\n\n"
                           "⌨️ *Type your query below to proceed*")

        back_keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("⬅️ Back to Menu", callback_data='menu_main')
        ]])

        await query.edit_message_text(text=format_text,
                                      reply_markup=back_keyboard)
        context.user_data['expecting_query'] = True
        return


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_text = update.message.text

    if context.user_data.get('expecting_query'):
        selected_service = context.user_data.get('selected_service', 'unknown')

        service_names = {
            'service_ssn': '🔐 SSN',
            'service_ssn_dob': '🔐 SSN & DOB',
            'service_ssn_dl': '🔐 SSN & DL',
            'service_ssn_dl_dob': '🔐 SSN DL & DOB',
            'service_dl': '🚗 DL',
            'service_dl2': '🚗 DL2',
            'service_adl': '🚗 ADL',
            'service_dob': '🎂 DOB',
            'service_ein': '🏢 EIN',
            'service_pl': '👤 PL',
            'service_phone': '📞 Phone',
            'service_credit': '📄 Credit Score',
            'service_rev_phone': '📞 Reverse Phone',
            'service_rev_address': '🏠 Reverse Address',
            'service_rev_mail': '📧 Reverse Mail',
            'service_rev_dl': '🚗 Reverse DL',
            'service_rev_ssn': '⚪ Reverse SSN',
            'service_prem_tlo': '⭐ TLO',
            'service_prem_tlo2': '💎 TLO2',
            'service_prem_mvr': '🚗 MVR',
            'service_prem_vin': '🚗 VIN',
            'service_prem_lp': '🚗 LP',
            'service_prem_issue_exp': '📋 Issue/Exp',
            'service_prem_dea': '🏆 DEA',
        }

        service_name = service_names.get(selected_service, 'Unknown')
        logger.info(
            f"User {user_id} requested {service_name}: {user_text[:50]}")

        processing_msg = await update.message.reply_text(
            f"🔍 **Processing {service_name} Request...**\n\n"
            f"📝 Query: `{user_text[:40]}`\n\n"
            "📊 Accessing secure databases...\n"
            "⏳ Generating report...")

        await asyncio.sleep(1)

        results = search_person(user_text)

        if results:
            for i, person in enumerate(results[:3], 1):
                result_lines = []
                result_lines.append(f"👤 Name: {person['name']}")
                if person.get('address'):
                    result_lines.append(f"🏠 Address: {person['address']}")
                if person.get('city') or person.get('state'):
                    result_lines.append(
                        f"📍 Location: {person.get('city', '')}, {person.get('state', '')} {person.get('zip', '')}"
                    )
                if person.get('county'):
                    result_lines.append(f"🗺️ County: {person['county']}")

                if 'ssn' in selected_service and person.get('ssn'):
                    result_lines.append(f"🔐 SSN: {format_ssn(person['ssn'])}")
                if 'dob' in selected_service and person.get('dob'):
                    result_lines.append(f"🎂 DOB: {format_dob(person['dob'])}")
                if 'phone' in selected_service and person.get('phone'):
                    result_lines.append(f"📞 Phone: {person['phone']}")
                if 'pl' in selected_service or 'tlo' in selected_service:
                    if person.get('ssn'):
                        result_lines.append(
                            f"🔐 SSN: {format_ssn(person['ssn'])}")
                    if person.get('dob'):
                        result_lines.append(
                            f"🎂 DOB: {format_dob(person['dob'])}")
                    if person.get('phone'):
                        result_lines.append(f"📞 Phone: {person['phone']}")
                    if person.get('aka1'):
                        result_lines.append(f"📝 AKA: {person['aka1']}")

                result_text = '\n'.join(result_lines)

                report = (
                    f"✅ **REPORT: {service_name}** (Result {i}/{len(results[:3])})\n\n"
                    f"📝 **Query:** `{user_text}`\n"
                    f"📊 **Status:** COMPLETE\n"
                    f"🔓 **Access:** FULL PRIVILEGES\n\n"
                    "━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📋 **Results:**\n```\n{result_text}\n```\n"
                    "━━━━━━━━━━━━━━━━━━━━━━\n\n"
                    "🌐 **Service provided by FRENESIS Network.**")

                if i == 1:
                    await processing_msg.edit_text(report)
                else:
                    await update.message.reply_text(report)
        else:
            report = (
                f"❌ **REPORT: {service_name}**\n\n"
                f"📝 **Query:** `{user_text}`\n"
                f"📊 **Status:** NO RESULTS\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n"
                "📋 **Results:**\n```\nNo records found for this query.\nPlease try a different search.\n```\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n\n"
                "🌐 **Service provided by FRENESIS Network.**")
            await processing_msg.edit_text(report)

        context.user_data['expecting_query'] = False
        context.user_data['selected_service'] = None

        await update.message.reply_text(get_header_text(),
                                        reply_markup=full_menu_keyboard())
    else:
        await update.message.reply_text(get_header_text(),
                                        reply_markup=full_menu_keyboard())


def main():
    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.run_polling()


if __name__ == '__main__':
    main()
