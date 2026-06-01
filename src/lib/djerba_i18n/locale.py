import os

# Ordered fallback chain: most specific locale first, 'en' always last.
_FALLBACK: dict[str, list[str]] = {
    'en':    ['en'],
    'fr':    ['fr-CA', 'en'],
    'fr-CA': ['fr-CA', 'en'],
}

_DEFAULT = 'en'


def get() -> str:
    raw = os.environ.get('DJERBA_LOCALE', _DEFAULT).strip()
    return raw if raw in _FALLBACK else _DEFAULT


def fallback_chain(locale: str | None = None) -> list[str]:
    loc = locale if locale is not None else get()
    return _FALLBACK.get(loc, [_DEFAULT])
