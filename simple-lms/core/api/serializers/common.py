"""Helper format nilai umum untuk serialisasi API."""


def iso(value):
    return value.isoformat() if value else None


def clock(value):
    return value.strftime('%H:%M') if value else None
