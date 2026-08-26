"""fr-CA wrapper for djerba_mcgill.plugins.genomic_landscape_mcgill."""

import os
from djerba_mcgill.plugins.genomic_landscape_mcgill.plugin import main as _Base
import djerba_mcgill.plugins.genomic_landscape_mcgill.constants as glc
from djerba_i18n.merge import publish_fr
from djerba_i18n.strings import get_metric_text


def _translate_biomarkers(results: dict, translations: dict) -> dict:
    for marker in results.get(glc.BIOMARKERS, {}).values():
        if glc.METRIC_TEXT in marker:
            marker[glc.METRIC_TEXT] = translations.get(marker[glc.METRIC_TEXT], marker[glc.METRIC_TEXT])
    ctdna = results.get(glc.CTDNA, {})
    if glc.CTDNA_ELIGIBILITY in ctdna:
        ctdna[glc.CTDNA_ELIGIBILITY] = translations.get(ctdna[glc.CTDNA_ELIGIBILITY], ctdna[glc.CTDNA_ELIGIBILITY])
    return results


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    def extract(self, config):
        data = super().extract(config)
        data['results'] = _translate_biomarkers(data['results'], get_metric_text())
        return publish_fr(data)
