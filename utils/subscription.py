from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest, Forbidden
from database import db

class SubscriptionAccessError(RuntimeError):
    pass

_channel_identifier_cache = {}
_bot_access_cache = {}
_bot_id_cache = {}

async def check_all_subscriptions(bot, user_id):
    """Cek semua channel - return list yang BELUM subscribe"""
    channels = db.get_promoted_channels()
    unsubscribed = []
    
    for channel in channels:
        is_subscribed = await check_single_channel(bot, user_id, channel)
        if not is_subscribed:
            unsubscribed.append(channel)
    
    return unsubscribed

async def get_bot_id(bot):
    cache_key = id(bot)
    bot_id = _bot_id_cache.get(cache_key)
    if bot_id:
        return bot_id
    me = await bot.get_me()
    _bot_id_cache[cache_key] = me.id
    return me.id

async def resolve_channel_identifiers(bot, channel):
    cache_key = channel.get("chat_id") or channel.get("url") or channel.get("name")
    cached = _channel_identifier_cache.get(cache_key)
    if cached:
        return cached

    raw_url = (channel.get("url") or "").strip()
    slug = raw_url.split("/")[-1].split("?")[0].replace("@", "")
    candidates = []

    chat_id = channel.get("chat_id")
    if isinstance(chat_id, int):
        candidates.append(chat_id)
    else:
        try:
            candidates.append(int(chat_id))
        except (TypeError, ValueError):
            pass

    if slug:
        if slug.isdigit():
            candidates.append(int(f"-100{slug}"))
        candidates.extend([f"@{slug}", slug])
    if raw_url:
        candidates.append(raw_url)

    resolved = list(dict.fromkeys(candidates))
    for candidate in list(resolved):
        try:
            chat = await bot.get_chat(candidate)
            resolved.insert(0, chat.id)
        except (BadRequest, Forbidden):
            continue
        except Exception:
            continue

    result = []
    seen = set()
    for item in resolved:
        if item and item not in seen:
            seen.add(item)
            result.append(item)

    _channel_identifier_cache[cache_key] = result
    return result

async def ensure_bot_access(bot, channel_id, channel_name):
    cache_key = (channel_id, id(bot))
    if _bot_access_cache.get(cache_key):
        return True

    bot_id = await get_bot_id(bot)
    try:
        member = await bot.get_chat_member(channel_id, bot_id)
        if member.status in ["administrator", "creator"]:
            _bot_access_cache[cache_key] = True
            return True
        reason = f"Bot must be admin with member access in {channel_name}."
    except Forbidden:
        reason = f"Bot has no permission to view members in {channel_name}; grant admin rights."
    except BadRequest as e:
        message = str(e).lower()
        if "member list is inaccessible" in message or "participants_too_much" in message:
            reason = f"Enable 'See member list' permission for the bot in {channel_name}."
        else:
            reason = f"Cannot access {channel_name}: {e}"
    except Exception as e:
        reason = f"Access error for {channel_name}: {e}"

    _bot_access_cache.pop(cache_key, None)
    raise SubscriptionAccessError(reason)

async def check_single_channel(bot, user_id, channel):
    channel_username = channel["url"].split("/")[-1].replace("@", "").strip()
    identifiers = await resolve_channel_identifiers(bot, channel)
    access_error = None

    for channel_id in identifiers:
        try:
            await ensure_bot_access(bot, channel_id, channel["name"])
        except SubscriptionAccessError as err:
            access_error = err
            continue

        try:
            member = await bot.get_chat_member(channel_id, user_id)
            status = member.status
            if status in ["member", "administrator", "creator"]:
                return True
            if status in ["left", "kicked", "restricted", "banned"]:
                return False

        except BadRequest as e:
            error_msg = str(e).lower()
            if any(key in error_msg for key in ["user not found", "user_not_participant", "user is not a member"]):
                return False
            if any(key in error_msg for key in ["member list is inaccessible", "participants_too_much", "channel_private"]):
                continue
            if "chat not found" in error_msg or "chat_id_invalid" in error_msg:
                continue
            return False
        except Forbidden:
            continue
        except Exception:
            continue

    if access_error:
        print(f"⚠️ {access_error}")
    else:
        print(f"❌ All methods failed for {channel.get('url')}")
    return False

async def get_subscription_status(bot, user_id):
    """Get subscription status untuk semua channel"""
    channels = db.get_promoted_channels()
    status = {}
    
    for channel in channels:
        is_subscribed = await check_single_channel(bot, user_id, channel)
        status[channel['name']] = is_subscribed
    
    return status

def get_unsubscribed_channels_keyboard(unsubscribed_channels):
    """Keyboard dengan link channel yang belum disubscribe"""
    keyboard = []
    
    for channel in unsubscribed_channels:
        button_text = f"❌ {channel['name']}"
        keyboard.append([InlineKeyboardButton(button_text, url=f"https://{channel['url']}")])
    
    return InlineKeyboardMarkup(keyboard)

async def get_all_channels_keyboard_with_status(bot, user_id):
    """Keyboard dengan status subscription (✅/❌)"""
    channels = db.get_promoted_channels()
    status = await get_subscription_status(bot, user_id)
    keyboard = []
    
    for channel in channels:
        emoji = "✅" if status.get(channel['name'], False) else "❌"
        button_text = f"{emoji} {channel['name']}"
        keyboard.append([InlineKeyboardButton(button_text, url=f"https://{channel['url']}")])
    
    return InlineKeyboardMarkup(keyboard)
