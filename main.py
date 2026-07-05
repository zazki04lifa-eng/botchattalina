"""
Standalone Telegram bot powered by DeepSeek AI.
Designed for Koyeb free-tier deployment (no sleep).

Architecture:
  - Uses python-telegram-bot (v21.x) for Telegram long-polling
  - Calls DeepSeek API via OpenAI-compatible endpoint
  - HTTP health check server for Koyeb container monitoring
  - Minimal footprint suitable for Koyeb free tier

Environment variables:
  TELEGRAM_BOT_TOKEN   - Telegram Bot Token from @BotFather
  ALLOWED_USER_IDS     - Comma-separated Telegram user IDs allowed to chat
  DEEPSEEK_API_KEY     - DeepSeek API key (from platform.deepseek.com)
  DEEPSEEK_BASE_URL    - DeepSeek API base URL (default: https://api.deepseek.com/v1)
  DEEPSEEK_MODEL       - Model name (default: deepseek-chat)
  SYSTEM_PROMPT        - Optional system prompt for the AI
  PORT                 - HTTP health check port (default: 8080)
"""

import asyncio
import json
import logging
import os
import threading
from typing import Optional

import httpx
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

# ── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── Configuration ──────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN: str = os.environ.get("TELEGRAM_BOT_TOKEN", "")
ALLOWED_USER_IDS: list[int] = [
    int(uid.strip())
    for uid in os.environ.get("ALLOWED_USER_IDS", "").split(",")
    if uid.strip()
]
if not ALLOWED_USER_IDS:
    fallback = os.environ.get("TELEGRAM_ALLOWED_USERS", "")
    ALLOWED_USER_IDS = [
        int(uid.strip())
        for uid in fallback.split(",")
        if uid.strip()
    ]

DEEPSEEK_API_KEY: str = os.environ.get(
    "DEEPSEEK_API_KEY",
    os.environ.get("OPENAI_API_KEY", ""),
)
DEEPSEEK_BASE_URL: str = os.environ.get(
    "DEEPSEEK_BASE_URL",
    os.environ.get("OPENAI_BASE_URL", "https://api.deepseek.com/v1"),
)
DEEPSEEK_MODEL: str = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
SYSTEM_PROMPT: str = os.environ.get(
    "SYSTEM_PROMPT",
    "Anda adalah asisten AI yang membantu, ramah, dan efisien. "
    "Balas dalam bahasa Indonesia kecuali pengguna berbicara dalam bahasa lain.",
)

# HTTP client for DeepSeek API calls
_http_client: Optional[httpx.AsyncClient] = None


def get_http_client() -> httpx.AsyncClient:
    """Return a reusable async HTTP client (lazy-init)."""
    global _http_client
    if _http_client is None:
        _http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(120.0, connect=10.0),
            limits=httpx.Limits(max_keepalive_connections=5),
        )
    return _http_client


# ── Authorization ──────────────────────────────────────────────────────────
def is_authorized(user_id: int) -> bool:
    """Check if a Telegram user is allowed to use this bot."""
    if not ALLOWED_USER_IDS:
        # If no allowlist is configured, deny by default
        logger.warning("No ALLOWED_USER_IDS configured — denying all users.")
        return False
    return user_id in ALLOWED_USER_IDS


# ── DeepSeek API ───────────────────────────────────────────────────────────
async def call_deepseek(
    messages: list[dict],
    model: str = DEEPSEEK_MODEL,
) -> str:
    """
    Call DeepSeek's chat completions API (OpenAI-compatible).

    Args:
        messages: List of message dicts with 'role' and 'content'.
        model:    Model identifier.

    Returns:
        The assistant's response text.

    Raises:
        RuntimeError on API failure.
    """
    client = get_http_client()
    url = f"{DEEPSEEK_BASE_URL.rstrip('/')}/chat/completions"

    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": 4096,
        "temperature": 0.7,
        "stream": False,
    }

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }

    logger.info("Calling DeepSeek API: model=%s", model)

    try:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        choices = data.get("choices", [])
        if not choices:
            raise RuntimeError("Empty 'choices' in DeepSeek response")

        content = choices[0].get("message", {}).get("content", "")
        return content.strip()

    except httpx.HTTPStatusError as exc:
        body = exc.response.text[:500]
        logger.error("DeepSeek API HTTP %s: %s", exc.response.status_code, body)
        raise RuntimeError(f"DeepSeek API returned HTTP {exc.response.status_code}") from exc

    except httpx.TimeoutException:
        logger.error("DeepSeek API timed out")
        raise RuntimeError("DeepSeek API request timed out")

    except Exception as exc:
        logger.error("DeepSeek API error: %s", exc)
        raise RuntimeError(f"Failed to call DeepSeek: {exc}") from exc


# ── Handlers ───────────────────────────────────────────────────────────────
async def start(update: Update, _context) -> None:
    """Handle /start command."""
    user = update.effective_user
    if not is_authorized(user.id):
        await update.message.reply_text(
            "Maaf, Anda tidak memiliki akses ke bot ini. 🙇"
        )
        return

    await update.message.reply_text(
        f"Halo {user.first_name}! Saya adalah bot AI yang didukung oleh DeepSeek. "
        f"Kirim pesan apa pun, dan saya akan merespons! 🚀\n\n"
        f"Commands:\n"
        f"/start - Tampilkan pesan ini\n"
        f"/help - Bantuan\n"
        f"/new - Mulai percakapan baru\n"
        f"/model - Tampilkan model yang digunakan"
    )


async def help_command(update: Update, _context) -> None:
    """Handle /help command."""
    if not is_authorized(update.effective_user.id):
        await update.message.reply_text("Maaf, Anda tidak memiliki akses.")
        return

    await update.message.reply_text(
        "🤖 *DeepSeek Telegram Bot*\n\n"
        "Cukup kirim pesan dan saya akan merespons menggunakan DeepSeek AI.\n\n"
        "*/start* - Tampilkan pesan sambutan\n"
        "*/help* - Tampilkan bantuan ini\n"
        "*/new* - Mulai percakapan baru (hapus riwayat)\n"
        "*/model* - Tampilkan model AI yang sedang digunakan\n\n"
        "Ditenagai oleh DeepSeek dan Koyeb 🚀",
        parse_mode="Markdown",
    )


async def show_model(update: Update, _context) -> None:
    """Handle /model command."""
    if not is_authorized(update.effective_user.id):
        await update.message.reply_text("Maaf, Anda tidak memiliki akses.")
        return

    await update.message.reply_text(
        f"🧠 *Model AI:* `{DEEPSEEK_MODEL}`\n"
        f"🔗 *Endpoint:* `{DEEPSEEK_BASE_URL}`",
        parse_mode="Markdown",
    )


async def new_conversation(update: Update, context) -> None:
    """Handle /new command — clear conversation history."""
    if not is_authorized(update.effective_user.id):
        await update.message.reply_text("Maaf, Anda tidak memiliki akses.")
        return

    user_id = str(update.effective_user.id)
    context.chat_data.pop(f"history_{user_id}", None)
    await update.message.reply_text(
        "🗑 Percakapan baru dimulai! Riwayat sebelumnya telah dihapus."
    )


async def handle_message(update: Update, context) -> None:
    """
    Handle incoming text messages.
    Maintains per-user conversation history within the session.
    """
    user = update.effective_user
    if not is_authorized(user.id):
        logger.warning("Unauthorized access attempt by user %s (%d)", user.full_name, user.id)
        return

    # Show typing indicator
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    # Build conversation history
    user_id = str(user.id)
    history_key = f"history_{user_id}"
    messages: list[dict] = context.chat_data.get(history_key, [])

    # Add system prompt if starting fresh
    if not messages:
        messages.append({"role": "system", "content": SYSTEM_PROMPT})

    # Add user message
    user_text = update.message.text.strip()
    messages.append({"role": "user", "content": user_text})

    try:
        # Call DeepSeek API
        reply = await call_deepseek(messages)

        # Add assistant response to history
        messages.append({"role": "assistant", "content": reply})

        # Keep history manageable (last ~40 messages)
        if len(messages) > 42:
            # Keep system prompt + last 40 messages
            system_msg = messages[0] if messages[0]["role"] == "system" else None
            messages = messages[-40:]
            if system_msg:
                messages.insert(0, system_msg)

        context.chat_data[history_key] = messages

        # Send reply (split if too long for Telegram)
        MAX_TG_LENGTH = 4096
        if len(reply) <= MAX_TG_LENGTH:
            await update.message.reply_text(reply)
        else:
            for i in range(0, len(reply), MAX_TG_LENGTH):
                chunk = reply[i : i + MAX_TG_LENGTH]
                await update.message.reply_text(chunk)

    except RuntimeError as exc:
        error_msg = str(exc)
        logger.error("Failed to process message: %s", error_msg)
        await update.message.reply_text(
            f"❌ Maaf, terjadi kesalahan saat memproses pesan Anda.\n"
            f"`{error_msg}`",
            parse_mode="Markdown",
        )


# ── Error Handler ──────────────────────────────────────────────────────────
async def error_handler(update: object, context) -> None:
    """Log errors caused by updates."""
    logger.error("Update %s caused error %s", update, context.error)


# ── Health Check (HTTP server for Koyeb) ──────────────────────────────────
def _run_health_check():
    """
    Simple HTTP health check server for Koyeb in a separate thread.
    Koyeb requires an HTTP endpoint that returns 200 OK to consider
    the container healthy. This runs alongside the bot polling.
    """
    import http.server
    import socket

    host = "0.0.0.0"
    port = int(os.environ.get("PORT", "8080"))

    class HealthHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/health":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok", "service": "telegram-deepseek-bot"}).encode())
            else:
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"OK")

        def log_message(self, format, *args):
            # Suppress default logging for each request
            pass

    server = http.server.HTTPServer((host, port), HealthHandler)
    server.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.timeout = 1.0

    logger.info("Health check HTTP server listening on %s:%d", host, port)
    while True:
        try:
            server.handle_request()
        except TimeoutError:
            continue
        except OSError:
            break

    server.server_close()


# ── Main ───────────────────────────────────────────────────────────────────
def main() -> None:
    """Start the bot (synchronous entry point for python-telegram-bot v22+)."""
    # Validate configuration
    if not TELEGRAM_BOT_TOKEN:
        logger.critical("TELEGRAM_BOT_TOKEN is not set!")
        raise SystemExit(1)

    if not DEEPSEEK_API_KEY:
        logger.critical("DEEPSEEK_API_KEY / OPENAI_API_KEY is not set!")
        raise SystemExit(1)

    if not ALLOWED_USER_IDS:
        logger.warning("No ALLOWED_USER_IDS set! All users will be denied.")

    logger.info(
        "Starting bot: model=%s, endpoint=%s, allowed_users=%s",
        DEEPSEEK_MODEL,
        DEEPSEEK_BASE_URL,
        ALLOWED_USER_IDS,
    )

    # Start health check HTTP server in a background thread
    health_thread = threading.Thread(target=_run_health_check, daemon=True)
    health_thread.start()
    logger.info("Health check thread started")

    # Build application
    app = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .build()
    )

    # Register handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("model", show_model))
    app.add_handler(CommandHandler("new", new_conversation))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(error_handler)

    # run_polling manages its own event loop in v22+
    logger.info("Bot started polling...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    # In v22+, run_polling handles the event loop internally
    main()
