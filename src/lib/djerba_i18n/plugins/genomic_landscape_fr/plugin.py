"""fr-CA wrapper for djerba.plugins.genomic_landscape."""

import os
from djerba.plugins.genomic_landscape.plugin import main as _Base
import djerba.plugins.genomic_landscape.constants as glc

# Maps English METRIC_TEXT values to French equivalents.
# Keys are exact strings produced by tmb.py, msi.py, hrd.py.
_METRIC_TEXT_FR = {
    # TMB
    'Tumour Mutational Burden High (TMB-H, &#8805 10 coding mutations / Mb)':
        'Fardeau mutationnel tumoral élevé (TMB-H, &#8805 10 mutations codantes / Mb)',
    'Tumour Mutational Burden Low (TMB-L, < 10 coding mutations / Mb)':
        'Fardeau mutationnel tumoral faible (TMB-L, < 10 mutations codantes / Mb)',
    # MSI
    'Microsatellite Instability High (MSI-H)':
        'Instabilité microsatellitaire élevée (MSI-H)',
    'Microsatellite Stable (MSS)':
        'Microsatellites stables (MSS)',
    'Unknown Microsatellite Instability Status':
        'Statut d\'instabilité microsatellitaire inconnu',
    # HRD
    'Homologous Recombination Deficiency (HRD)':
        'Déficience en recombinaison homologue (DRH)',
    'Homologous Recombination Proficiency':
        'Compétence en recombinaison homologue',
    'Undetermined':
        'Indéterminé',
    'Unknown':
        'Inconnu',
    # ctDNA eligibility
    'eligible':   'éligible',
    'ineligible': 'non éligible',
}


def _translate_biomarkers(results: dict) -> dict:
    """Translate METRIC_TEXT values in-place within the results dict."""
    biomarkers = results.get(glc.BIOMARKERS, {})
    for marker in biomarkers.values():
        key = glc.METRIC_TEXT
        if key in marker:
            marker[key] = _METRIC_TEXT_FR.get(marker[key], marker[key])
    ctdna = results.get(glc.CTDNA, {})
    if glc.CTDNA_ELIGIBILITY in ctdna:
        ctdna[glc.CTDNA_ELIGIBILITY] = _METRIC_TEXT_FR.get(
            ctdna[glc.CTDNA_ELIGIBILITY], ctdna[glc.CTDNA_ELIGIBILITY]
        )
    return results


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    def extract(self, config):
        data = super().extract(config)
        data['results'] = _translate_biomarkers(data['results'])
        return data
