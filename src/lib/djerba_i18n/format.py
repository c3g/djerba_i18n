"""
Locale-aware number formatting.

Djerba's html_builder.make_ordinal() is English-only ("1st", "2nd", "11th").
French uses "1er" for one and "e" for everything else, so a report rendered in
fr-CA needs its own rule rather than the English suffix or a bare digit.
"""

from djerba.util.html import html_builder
from djerba_i18n.locale import get as get_locale


def ordinal(value, locale: str | None = None) -> str:
    """Return *value* as an ordinal in the active locale."""
    loc = locale if locale is not None else get_locale()
    if loc.startswith('fr'):
        return '{0}er'.format(value) if int(value) == 1 else '{0}e'.format(value)
    return html_builder().make_ordinal(value)
