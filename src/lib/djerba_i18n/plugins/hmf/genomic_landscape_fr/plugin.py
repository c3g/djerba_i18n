"""fr-CA wrapper for hmf_djerba.plugins.hmf.genomic_landscape."""

import os
from hmf_djerba.plugins.hmf.genomic_landscape.plugin import main as _Base
import hmf_djerba.plugins.hmf.genomic_landscape.constants as glc
from djerba_i18n.localized import Localized, translate
from djerba_i18n.merge import publish_fr
from djerba_i18n.strings import get_metric_text


def _translate_biomarkers(results: dict, translations: dict, missing: list[str] | None = None) -> dict:
    for marker in results.get(glc.BIOMARKERS, {}).values():
        if glc.METRIC_TEXT in marker:
            marker[glc.METRIC_TEXT] = translate(marker[glc.METRIC_TEXT], translations, missing)
    return results


class main(Localized, _Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    @staticmethod
    def localize(data, missing=None):
        data['results'] = _translate_biomarkers(data['results'], get_metric_text(), missing)
        return publish_fr(data)
