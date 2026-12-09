"""fr-CA wrapper for hmf_djerba.plugins.hmf.genomic_landscape."""

import os
from hmf_djerba.plugins.hmf.genomic_landscape.plugin import main as _Base
import hmf_djerba.plugins.hmf.genomic_landscape.constants as glc
from djerba_i18n.merge import publish_fr
from djerba_i18n.strings import get_metric_text


def _translate_biomarkers(results: dict, translations: dict) -> dict:
    for marker in results.get(glc.BIOMARKERS, {}).values():
        if glc.METRIC_TEXT in marker:
            marker[glc.METRIC_TEXT] = translations.get(marker[glc.METRIC_TEXT], marker[glc.METRIC_TEXT])
    return results


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    def extract(self, config):
        data = super().extract(config)
        data['results'] = _translate_biomarkers(data['results'], get_metric_text())
        return publish_fr(data)
