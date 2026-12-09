"""
Tests for the fr-CA wrappers over the hmf_djerba sections: hmf.wgts.snv_indel_fr,
hmf.wgts.cnv_purple_fr and hmf.fusion_fr.

They need djerba and hmf_djerba installed, but no network, OncoKB or R. Run from a
temporary directory against the installed package:

    python -m unittest discover -s tests
"""

import importlib
import logging
import os
import tempfile
import unittest
from unittest import mock

import djerba.core.constants as core_constants
import djerba.plugins.wgts.snv_indel.constants as sic
from djerba.core.loaders import plugin_loader
from djerba.core.workspace import workspace

import hmf_djerba.plugins.hmf.fusion.constants as fc
import hmf_djerba.plugins.hmf.wgts.cnv_purple.constants as pc

SECTIONS = ('hmf.wgts.snv_indel', 'hmf.wgts.cnv_purple', 'hmf.fusion')

FUSION_ROW = {
    core_constants.ONCOKB: '1',
    fc.ONCOKB_LINK: 'GENE1::GENE2',
    fc.TRANSLOCATION: 't(1;2)',
    fc.FRAME: 'NA',
    fc.MUTATION_EFFECT: 'Likely Loss-of-function',
}


def fusion_results(body):
    return {
        fc.TOTAL_VARIANTS: 7,
        fc.CLINICALLY_RELEVANT_VARIANTS: len(body),
        fc.NCCN_RELEVANT_VARIANTS: 0,
        fc.BODY: body,
    }


class TestHmfSections(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='hmf_sections_fr_')
        self.env = mock.patch.dict(os.environ, {
            'DJERBA_PACKAGES': 'djerba:hmf_djerba:djerba_i18n',
            'DJERBA_LOCALE': 'fr-CA',
        })
        self.env.start()
        self.loader = plugin_loader(log_level=logging.CRITICAL)

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def load(self, name):
        return self.loader.load(name, workspace(self.tmp.name, log_level=logging.CRITICAL))

    def render(self, name, results):
        return self.load(name).render({core_constants.RESULTS: results})

    def test_inherit_hmf_sections_and_params(self):
        for name in SECTIONS:
            with self.subTest(name):
                fr, hmf = self.load(name + '_fr'), self.load(name)
                self.assertIsInstance(fr, type(hmf))
                self.assertEqual(fr.ini_required, hmf.ini_required)
                self.assertEqual(fr.ini_defaults, hmf.ini_defaults)

    def test_extract_publishes_for_fr_mergers(self):
        for name in SECTIONS:
            with self.subTest(name):
                base = importlib.import_module('hmf_djerba.plugins.{0}.plugin'.format(name)).main
                inputs = {'treatment_options_merger': ['t'], 'gene_information_merger': ['g']}
                with mock.patch.object(base, 'extract',
                                       return_value={core_constants.MERGE_INPUTS: inputs}):
                    out = self.load(name + '_fr').extract(None)[core_constants.MERGE_INPUTS]
                self.assertEqual(out['treatment_options_fr_merger'], ['t'])
                self.assertEqual(out['gene_information_fr_merger'], ['g'])

    def test_snv_indel_in_french(self):
        html = self.render('hmf.wgts.snv_indel_fr', {
            sic.SOMATIC_MUTATIONS: 5, sic.CODING_SEQUENCE_MUTATIONS: 3, sic.ONCOGENIC_MUTATIONS: 0,
        })
        self.assertIn('mutation(s) somatique(s)', html)

    def test_cnv_purple_in_french(self):
        html = self.render('hmf.wgts.cnv_purple_fr', {
            pc.PERCENT_GENOME_ALTERED: 29, pc.TOTAL_VARIANTS: 4,
            pc.CLINICALLY_RELEVANT_VARIANTS: 0, pc.CNV_PLOT: '',
        })
        self.assertIn('Variation du nombre de copies', html)

    def test_fusion_in_french(self):
        html = self.render('hmf.fusion_fr', fusion_results([FUSION_ROW]))
        for text in ('FUSIONS ET VARIANTS', 'ont subi un réarrangement',
                     'Cadre de lecture', 'GENE1::GENE2'):
            self.assertIn(text, html)
        for text in ('Rearrangement', 'CDS Frame', 'Mutation Effect', 'according to'):
            self.assertNotIn(text, html)

    def test_fusion_without_rows_has_no_table(self):
        html = self.render('hmf.fusion_fr', fusion_results([]))
        self.assertIn('FUSIONS ET VARIANTS', html)
        self.assertNotIn('<table class="variants"', html)


if __name__ == '__main__':
    unittest.main()
