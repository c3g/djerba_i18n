"""fr-CA wrapper for djerba_mcgill.plugins.ctdna_eligibility (optional dependency)."""

import os

try:
    import djerba_mcgill.plugins.ctdna_eligibility.constants as constants
    from djerba_mcgill.plugins.ctdna_eligibility.plugin import main as _Base
except ModuleNotFoundError as err:
    if err.name == 'djerba_mcgill':
        raise ImportError(
            "Section ctdna_eligibility_fr requires the optional package djerba_mcgill, "
            "which is not installed"
        ) from err
    if (err.name or '').startswith('djerba_mcgill.'):
        raise ImportError(
            "Section ctdna_eligibility_fr requires the optional package djerba_mcgill, "
            "but the installed djerba_mcgill does not provide plugins.ctdna_eligibility "
            "(a version that includes the ctdna_eligibility plugin is needed)"
        ) from err
    raise

from djerba_i18n.localized import Localized, translate
from djerba_i18n.strings import get_metric_text


class main(Localized, _Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    @staticmethod
    def localize(data, missing=None):
        ctdna = data['results'][constants.CTDNA]
        ctdna[constants.CTDNA_ELIGIBILITY] = translate(ctdna[constants.CTDNA_ELIGIBILITY], get_metric_text(), missing)
        return data
