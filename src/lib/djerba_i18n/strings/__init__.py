import importlib
from djerba_i18n.locale import fallback_chain, get as get_locale


def _load_attr(attr: str, locale: str | None) -> dict[str, str]:
    loc = locale if locale is not None else get_locale()
    result: dict[str, str] = {}
    for candidate in reversed(fallback_chain(loc)):   # 'en' first, locale on top
        mod_name = candidate.replace('-', '_')
        try:
            mod = importlib.import_module(f'djerba_i18n.strings.{mod_name}')
            result.update(getattr(mod, attr, {}))
        except ImportError:
            continue
    return result


def get_strings(locale: str | None = None) -> dict[str, str]:
    return _load_attr('STRINGS', locale)


def get_metric_text(locale: str | None = None) -> dict[str, str]:
    """Return a dict mapping English METRIC_TEXT values to their translation."""
    return _load_attr('METRIC_TEXT', locale)
