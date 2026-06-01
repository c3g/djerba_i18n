import importlib
from djerba_i18n.locale import fallback_chain, get as get_locale


def get_strings(locale: str | None = None) -> dict[str, str]:
    loc = locale if locale is not None else get_locale()
    result: dict[str, str] = {}
    for candidate in reversed(fallback_chain(loc)):   # 'en' first, locale on top
        mod_name = candidate.replace('-', '_')
        try:
            mod = importlib.import_module(f'djerba_i18n.strings.{mod_name}')
            result.update(mod.STRINGS)
        except ImportError:
            continue
    return result
