from cure import Latest_cure
from datetime import datetime, timedelta, timezone
import requests
import json
import os

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram_message(message):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram credentials are missing!")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "HTML"}
    try:
        requests.post(url, data=payload, timeout=10)
    except Exception as e:
        print(f"TELEGRAM SEND ERROR: {e}")

STATE_DOCUMENT = "state.json"
LIMIT = 100
TR_TIMEZONE = timezone(timedelta(hours=3))  # Turkey Time Zone (UTC+3) - GitHub servers use UTC

def statement():
    if os.path.exists(STATE_DOCUMENT):
        with open(STATE_DOCUMENT, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"Date": "", "Open": None, "Last_Alert_Price": None}

def save_statement(state):
    with open(STATE_DOCUMENT, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def deviation(current_price, reference_price):
    return abs(current_price - reference_price) >= LIMIT

def main():
    now = datetime.now(TR_TIMEZONE)
    today_str = now.strftime("%Y-%m-%d")
    hour = now.hour

    if now.weekday() >= 5 or not (9 <= hour < 18):
        print(f"[{now.strftime('%H:%M')}] MARKET CLOSED. NO NOTIFICATION.")
        return

    current_price = Latest_cure()
    if current_price is None:
        print("FAILED TO FETCH PRICE. SKIPPING THIS ROUND.")
        return

    state = statement()
    if state.get("Date") != today_str or state.get("Open") is None:
        state["Date"] = today_str
        state["Open"] = current_price
        state["Last_Alert_Price"] = current_price
        save_statement(state)

        send_telegram_message(
            f"<b>MARKET OPENED ({now.strftime('%H:%M')})</b>\n"
            f"OPENING PRICE: {state['Open']}\n"
            f"LIMIT: {LIMIT}\n"
        )
        print(f"[{now.strftime('%H:%M')}] OPENING PRICE: {state['Open']}")
        return

    open_price = state["Open"]
    # Eski state.json dosyasıyla uyumluluk için Last_Alert_Price yoksa open_price al
    last_alert_price = state.get("Last_Alert_Price", open_price)
    print(f"[{now.strftime('%H:%M')}] OPEN: {open_price} | REF: {last_alert_price} | CURRENT: {current_price}")

    if deviation(current_price, last_alert_price):
        direction = "UP" if current_price > last_alert_price else "DOWN"
        step_diff = current_price - last_alert_price
        total_diff = current_price - open_price

        send_telegram_message(
            f"<b>PRICE DEVIATION ALERT ({direction})</b>\n"
            f"OPENING PRICE: {open_price}\n"
            f"PREVIOUS REF: {last_alert_price}\n"
            f"CURRENT PRICE: {current_price} | <b>{now.strftime('%H:%M')}</b>\n"
            f"STEP CHANGE: {step_diff:+.2f} TL\n"
            f"TOTAL FROM OPEN: {total_diff:+.2f} TL\n"
        )
        state["Last_Alert_Price"] = current_price
        save_statement(state)

if __name__ == "__main__":
    main()
