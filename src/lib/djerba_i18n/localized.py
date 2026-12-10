"""
fr-CA changes made to the output of a stock plugin's extract().

A wrapper whose extract() output differs from the stock one puts that change in
localize(), and the Localized mixin runs it after the stock extract(). The JSON
converter (djerba_i18n.convert) runs the same localize() on the data of an English
report, so a French report rendered from that JSON matches one extracted in French.
"""


def translate(value: str, translations: dict[str, str], missing: list[str] | None = None) -> str:
    """Return the translation of value, or value itself; note it in missing if it has none."""
    if value in translations:
        return translations[value]
    if missing is not None and value not in translations.values():
        missing.append(value)
    return value


class Localized:

    @staticmethod
    def localize(data: dict, missing: list[str] | None = None) -> dict:
        return data

    def extract(self, config):
        return self.localize(super().extract(config))
