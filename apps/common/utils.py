import threading

_thread_locals = threading.local()


def get_current_user():
    """Get the current user from thread-local storage."""
    return getattr(_thread_locals, "current_user", None)


def format_xof(amount):
    """Format amount in FCFA: 1500 -> '1 500 FCFA'"""
    formatted = f"{int(amount):,}".replace(",", " ")
    return f"{formatted} FCFA"


def format_phone_senegal(phone):
    """Ensure phone is in +221XXXXXXXXX format."""
    phone = str(phone).strip().replace(" ", "")
    if phone.startswith("+221"):
        return phone
    if phone.startswith("221"):
        return f"+{phone}"
    if phone.startswith("0"):
        return f"+221{phone[1:]}"
    return f"+221{phone}"
