"""
Tests for djerba_i18n.convert, the English report JSON to fr-CA converter.

They need djerba and hmf_djerba installed, but no network, OncoKB or R: the report
JSON is built by hand in the shape extract() writes. Run from a temporary directory
against the installed package:

    python -m unittest discover -s tests
"""

import copy
import importlib
import json
import os
import pkgutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import djerba.core.constants as core_constants

import hmf_djerba.plugins.hmf.genomic_landscape.constants as glc

import djerba_i18n.plugins
from djerba_i18n.convert import ConversionError, convert
from djerba_i18n.plugins.hmf.wgts.snv_indel_fr.plugin import main as snv_indel_fr

TMB_L = 'Tumour Mutational Burden Low (TMB-L, < 10 coding mutations / Mb)'
TMB_L_FR = 'Fardeau mutationnel tumoral faible (TMB-L, &lt; 10 mutations codantes / Mb)'


def section(results, **inputs):
    return {core_constants.RESULTS: results, core_constants.MERGE_INPUTS: inputs}


def report():
    """report JSON in the shape of a MoH report: one row per merger and section"""
    return {
        core_constants.CORE: {core_constants.REPORT_ID: 'SYN001-v1'},
        core_constants.PLUGINS: {
            'case_overview': section({
                'assay_description': 'Whole genome sequencing (WGS)',
                'primary_cancer': 'Synthetic carcinoma',
                'site_of_biopsy': 'Unknown',
            }),
            'hmf.genomic_landscape': section(
                {glc.BIOMARKERS: {'TMB': {glc.METRIC_TEXT: TMB_L}}},
                treatment_options_merger=['t1'],
            ),
            'hmf.wgts.snv_indel': section(
                {}, treatment_options_merger=['t2'], gene_information_merger=['g1'],
            ),
            'supplement.body': section({'template_dir': '/appendix'}),
        },
        core_constants.MERGERS: {'treatment_options_merger': {}, 'gene_information_merger': {}},
        core_constants.CONFIG: {'core': {}, 'case_overview': {}, 'treatment_options_merger': {}},
    }


class TestConvert(unittest.TestCase):

    def setUp(self):
        self.env = mock.patch.dict(os.environ, {
            'DJERBA_PACKAGES': 'djerba:hmf_djerba:djerba_i18n',
            'DJERBA_LOCALE': 'fr-CA',
        })
        self.env.start()

    def tearDown(self):
        self.env.stop()

    def test_sections_tables_values_and_appendix(self):
        english = report()
        data = convert(copy.deepcopy(english), '/appendix_fr')
        plugins = data[core_constants.PLUGINS]
        self.assertEqual(set(plugins), {'case_overview_fr', 'hmf.genomic_landscape_fr',
                                        'hmf.wgts.snv_indel_fr', 'supplement.body'})
        self.assertEqual(set(data[core_constants.MERGERS]),
                         {'treatment_options_fr_merger', 'gene_information_fr_merger'})
        self.assertEqual(set(data[core_constants.CONFIG]),
                         {'core', 'case_overview_fr', 'treatment_options_fr_merger'})
        inputs = plugins['hmf.wgts.snv_indel_fr'][core_constants.MERGE_INPUTS]
        self.assertEqual(inputs['treatment_options_fr_merger'], ['t2'])
        self.assertEqual(inputs['gene_information_fr_merger'], ['g1'])
        marker = plugins['hmf.genomic_landscape_fr'][core_constants.RESULTS][glc.BIOMARKERS]['TMB']
        self.assertEqual(marker[glc.METRIC_TEXT], TMB_L_FR)
        overview = plugins['case_overview_fr'][core_constants.RESULTS]
        self.assertEqual(overview['assay_description'], 'Séquençage du génome entier (SGE)')
        self.assertEqual(overview['primary_cancer'], 'Synthetic carcinoma')
        self.assertEqual(overview['site_of_biopsy'], 'Inconnu')
        self.assertEqual(plugins['supplement.body'][core_constants.RESULTS]['template_dir'], '/appendix_fr')
        self.assertEqual(english, report())

    def test_value_without_translation_is_kept_and_reported(self):
        data = report()
        data[core_constants.PLUGINS]['hmf.genomic_landscape'][core_constants.RESULTS] = {
            glc.BIOMARKERS: {'TMB': {glc.METRIC_TEXT: 'New TMB text'}}}
        missing = []
        out = convert(data, missing=missing)
        marker = out[core_constants.PLUGINS]['hmf.genomic_landscape_fr'][core_constants.RESULTS][glc.BIOMARKERS]['TMB']
        self.assertEqual(marker[glc.METRIC_TEXT], 'New TMB text')
        self.assertEqual(missing, ['New TMB text'])

    def test_errors(self):
        no_mergers = report()
        del no_mergers[core_constants.MERGERS]
        no_inputs = report()
        del no_inputs[core_constants.PLUGINS]['case_overview'][core_constants.MERGE_INPUTS]
        no_section = report()
        no_section[core_constants.PLUGINS]['synthetic.section'] = section({})
        no_merger = report()
        no_merger[core_constants.MERGERS]['synthetic_merger'] = {}
        for name, data, error in (
            ('json key', no_mergers, 'no mergers'),
            ('section key', no_inputs, 'no merge_inputs in section [case_overview]'),
            ('section', no_section, 'section [synthetic.section] has no fr-CA version'),
            ('merger', no_merger, 'merger [synthetic_merger] has no fr-CA version'),
        ):
            with self.subTest(name), self.assertRaisesRegex(ConversionError, error.replace('[', r'\[')):
                convert(data)

    def test_lost_merger_rows(self):
        with mock.patch.object(snv_indel_fr, 'localize', staticmethod(lambda data, missing=None: data)), \
                self.assertRaisesRegex(ConversionError, r'_fr_merger\] has \d rows in English and \d in fr-CA'):
            convert(report())

    def test_fr_sections_localize_after_stock_extract(self):
        # a French change made in an own extract() would be missed by the converter
        for module in pkgutil.walk_packages(djerba_i18n.plugins.__path__, 'djerba_i18n.plugins.'):
            if not module.name.endswith('.plugin'):
                continue
            with self.subTest(module.name):
                try:
                    plugin = importlib.import_module(module.name).main
                except ImportError:
                    continue
                self.assertNotIn('extract', plugin.__dict__)

    def test_command(self):
        with tempfile.TemporaryDirectory(prefix='convert_') as tmp:
            en, fr = os.path.join(tmp, 'en.json'), os.path.join(tmp, 'fr.json')
            data = report()
            data[core_constants.PLUGINS]['hmf.genomic_landscape'][core_constants.RESULTS] = {
                glc.BIOMARKERS: {'TMB': {glc.METRIC_TEXT: 'New TMB text'}}}
            with open(en, 'w') as out:
                json.dump(data, out)

            def run(locale, json_in=en):
                env = dict(os.environ, DJERBA_LOCALE=locale)
                return subprocess.run([sys.executable, '-m', 'djerba_i18n.convert', json_in, fr, '--appendix', '/a'],
                                      capture_output=True, text=True, env=env, check=False)

            done = run('fr-CA')
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("WARNING: no fr-CA text for 'New TMB text'", done.stderr)
            with open(fr) as in_file:
                self.assertIn('hmf.genomic_landscape_fr', json.load(in_file)[core_constants.PLUGINS])
            os.remove(fr)
            for locale, json_in in (('en', en), ('fr-CA', os.path.join(tmp, 'none.json'))):
                with self.subTest(locale=locale, json_in=json_in):
                    failed = run(locale, json_in)
                    self.assertEqual(failed.returncode, 1)
                    self.assertTrue(failed.stderr.startswith('ERROR: '))
                    self.assertFalse(os.path.exists(fr))


if __name__ == '__main__':
    unittest.main()
