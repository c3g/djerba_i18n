"""
Tests for the hmf.genomic_landscape_fr wrapper over hmf_djerba's hmf.genomic_landscape.

They need djerba and hmf_djerba installed, but no network, OncoKB or R: results are
built by hand in the shape hmf extract() produces, and the hmf extract() itself is
replaced with a stub. Run from a temporary directory against the installed package:

    python -m unittest discover -s tests
"""

import copy
import inspect
import logging
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import djerba.core.constants as core_constants
from djerba.core.loaders import plugin_loader
from djerba.core.workspace import workspace
from djerba.util.render_mako import mako_renderer

import hmf_djerba.plugins.hmf.genomic_landscape.constants as glc
from hmf_djerba.plugins.hmf.genomic_landscape.plugin import main as hmf_main

import djerba_i18n.plugins.hmf.genomic_landscape_fr.plugin as fr_plugin
from djerba_i18n.strings import get_metric_text

TMB_L = 'Tumour Mutational Burden Low (TMB-L, < 10 coding mutations / Mb)'
MSS = 'Microsatellite Stable (MSS)'
HR_PROFICIENCY = 'Homologous Recombination Proficiency'
NO_ENTRY = "unrecognized CHORD remark 'foo'"

PLUGIN_NAME = 'hmf.genomic_landscape_fr'
PACKAGES = 'djerba:hmf_djerba:djerba_i18n'

RETIRED_KEYS = ('can_report_msi', 'ctDNA', 'can_report_ctdna')


def biomarker(alt, call, text):
    return {
        glc.ALT: alt,
        glc.METRIC_ALTERATION: call,
        glc.METRIC_TEXT: text,
        glc.METRIC_PLOT: 'data:image/png;base64,AAAA',
    }


def hmf_results(hrd_call='HRP', hrd_text=HR_PROFICIENCY, can_report_hrd=True,
                reason=False, msi_call='MSS', msi_text=MSS):
    """results in the shape of hmf.genomic_landscape extract() @dfdf3cc"""
    return {
        glc.GENOMIC_LANDSCAPE_INFO: {
            glc.TMB_TOTAL: 1234,
            glc.TMB_PER_MB: 3.2,
            glc.PAN_CANCER_PERCENTILE: 41,
            glc.CANCER_SPECIFIC_PERCENTILE: 'NA',
            glc.CANCER_SPECIFIC_COHORT: 'NA',
        },
        glc.BIOMARKERS: {
            glc.TMB: biomarker('TMB', 'TMB-L', TMB_L),
            glc.HRD: biomarker('HRD', hrd_call, hrd_text),
            glc.MSI: biomarker('MSI', msi_call, msi_text),
        },
        glc.CAN_REPORT_HRD: can_report_hrd,
        glc.CANT_REPORT_HRD_REASON: reason,
    }


class RecordingDict(dict):
    """dict that records every key the template reads"""

    def __init__(self, *args, accessed=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.accessed = accessed if accessed is not None else set()

    def _wrap(self, key, value):
        self.accessed.add(key)
        if isinstance(value, dict) and not isinstance(value, RecordingDict):
            return RecordingDict(value, accessed=self.accessed)
        return value

    def get(self, key, default=None):
        return self._wrap(key, super().get(key, default))

    def __getitem__(self, key):
        return self._wrap(key, super().__getitem__(key))


class PluginTestBase(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='genomic_landscape_fr_')
        self.env = mock.patch.dict(os.environ, {'DJERBA_PACKAGES': PACKAGES})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def load_plugin(self):
        loader = plugin_loader(log_level=logging.ERROR)
        return loader.load(PLUGIN_NAME, workspace(self.tmp.name, log_level=logging.ERROR))


class TestImport(PluginTestBase):

    def test_subclass_of_hmf_main(self):
        self.assertTrue(issubclass(fr_plugin.main, hmf_main))

    def test_loader_resolves_fr_plugin_with_fr_template_dir(self):
        plugin = self.load_plugin()
        self.assertIsInstance(plugin, hmf_main)
        expected = os.path.dirname(os.path.abspath(fr_plugin.__file__))
        self.assertEqual(plugin.get_module_dir(), expected)
        self.assertTrue(os.path.isfile(os.path.join(expected, hmf_main.TEMPLATE_NAME)))

    def test_imports_without_djerba_mcgill(self):
        # Block djerba_mcgill in a fresh interpreter, then import the plugin and
        # render its template module, which are the code paths that used to need it.
        code = (
            "import sys\n"
            "class Block:\n"
            "    def find_spec(self, name, path=None, target=None):\n"
            "        if name == 'djerba_mcgill' or name.startswith('djerba_mcgill.'):\n"
            "            raise ImportError('blocked: ' + name)\n"
            "sys.meta_path.insert(0, Block())\n"
            "import os\n"
            "from mako.template import Template\n"
            "import djerba_i18n.plugins.hmf.genomic_landscape_fr.plugin as p\n"
            "Template(filename=os.path.join(os.path.dirname(p.__file__),"
            " p.main.TEMPLATE_NAME)).module\n"
            "print('OK')\n"
        )
        out = subprocess.run([sys.executable, '-c', code], capture_output=True,
                             text=True, cwd=self.tmp.name)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), 'OK')


class TestParams(PluginTestBase):

    def test_configure_and_specify_params_inherited(self):
        # REQ-017: the input contract is hmf's; no own params, sentinels or HRD logic
        for name in ('configure', 'specify_params'):
            self.assertNotIn(name, fr_plugin.main.__dict__)
            self.assertIs(getattr(fr_plugin.main, name), getattr(hmf_main, name))

    def test_same_ini_params_as_hmf(self):
        fr = self.load_plugin()
        hmf = hmf_main(**{
            core_constants.IDENTIFIER: PLUGIN_NAME,
            core_constants.MODULE_DIR: os.path.dirname(inspect.getfile(hmf_main)),
            core_constants.LOG_LEVEL: logging.ERROR,
            core_constants.LOG_PATH: None,
            core_constants.WORKSPACE: workspace(self.tmp.name, log_level=logging.ERROR),
        })
        self.assertEqual(fr.ini_required, hmf.ini_required)
        self.assertEqual(fr.ini_defaults, hmf.ini_defaults)
        self.assertIn(glc.CHORD_PATH, fr.ini_defaults)

    def test_overrides_only_template_dir_and_localize(self):
        # no own HRD path handling or other methods on top of hmf
        own = {k for k, v in fr_plugin.main.__dict__.items() if callable(v)}
        self.assertEqual(own, {'get_module_dir', 'localize'})


class TestTranslation(unittest.TestCase):

    def translate(self, env):
        with mock.patch.dict(os.environ, env, clear=False):
            if 'DJERBA_LOCALE' not in env:
                os.environ.pop('DJERBA_LOCALE', None)
            results = hmf_results(hrd_text=NO_ENTRY)
            return fr_plugin._translate_biomarkers(results, get_metric_text())

    def test_fr_ca(self):
        results = self.translate({'DJERBA_LOCALE': 'fr-CA'})
        markers = results[glc.BIOMARKERS]
        self.assertEqual(
            markers[glc.TMB][glc.METRIC_TEXT],
            'Fardeau mutationnel tumoral faible (TMB-L, &lt; 10 mutations codantes / Mb)'
        )
        self.assertNotIn('<', markers[glc.TMB][glc.METRIC_TEXT])
        self.assertEqual(markers[glc.MSI][glc.METRIC_TEXT], 'Microsatellites stables (MSS)')

    def test_hr_proficiency_fr_ca(self):
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'fr-CA'}):
            results = fr_plugin._translate_biomarkers(hmf_results(), get_metric_text())
        self.assertEqual(results[glc.BIOMARKERS][glc.HRD][glc.METRIC_TEXT],
                         'Compétence en recombinaison homologue')

    def test_missing_entry_falls_back_to_english(self):
        # INV-002
        results = self.translate({'DJERBA_LOCALE': 'fr-CA'})
        self.assertEqual(results[glc.BIOMARKERS][glc.HRD][glc.METRIC_TEXT], NO_ENTRY)

    def test_en_is_identity(self):
        # INV-001
        expected = hmf_results(hrd_text=NO_ENTRY)
        self.assertEqual(self.translate({'DJERBA_LOCALE': 'en'}), expected)

    def test_unset_is_identity(self):
        # INV-001
        expected = hmf_results(hrd_text=NO_ENTRY)
        self.assertEqual(self.translate({}), expected)

    def test_hmf_metric_texts_have_entries(self):
        # REQ-011: every fixed text hmf writes into Genomic biomarker text
        texts = [
            'Tumour Mutational Burden High (TMB-H, &#8805 10 coding mutations / Mb)',
            TMB_L,
            'Microsatellite Instability High (MSI-H)',
            MSS,
            'Unknown Microsatellite Instability Status',
            'Homologous Recombination Deficiency (HRD)',
            HR_PROFICIENCY,
        ]
        translations = get_metric_text('fr-CA')
        for text in texts:
            self.assertIn(text, translations)
        self.assertEqual(get_metric_text('en'), {})


class TestExtract(PluginTestBase):

    def test_extract_translates_and_publishes(self):
        hmf_data = {
            core_constants.MERGE_INPUTS: {'treatment_options_merger': [{'gene': 'Biomarker'}]},
            'results': hmf_results(),
        }
        plugin = self.load_plugin()
        with mock.patch.object(hmf_main, 'extract', return_value=copy.deepcopy(hmf_data)), \
                mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'fr-CA'}):
            data = plugin.extract(None)
        markers = data['results'][glc.BIOMARKERS]
        self.assertEqual(markers[glc.MSI][glc.METRIC_TEXT], 'Microsatellites stables (MSS)')
        inputs = data[core_constants.MERGE_INPUTS]
        self.assertEqual(inputs['treatment_options_fr_merger'],
                         hmf_data[core_constants.MERGE_INPUTS]['treatment_options_merger'])


class TestPublishFr(unittest.TestCase):

    def test_treatment_options_copied(self):
        from djerba_i18n.merge import publish_fr
        therapies = [{'tier': 'Approved', 'gene': 'Biomarker', 'alteration': 'TMB-H'}]
        data = {core_constants.MERGE_INPUTS: {'treatment_options_merger': therapies}}
        out = publish_fr(data)
        inputs = out[core_constants.MERGE_INPUTS]
        self.assertEqual(inputs['treatment_options_fr_merger'], therapies)
        self.assertEqual(inputs['treatment_options_merger'], therapies)


class TestTemplate(PluginTestBase):

    def render(self, results):
        plugin = self.load_plugin()
        accessed = set()
        data = {'results': RecordingDict(results, accessed=accessed)}
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'fr-CA'}):
            renderer = mako_renderer(plugin.get_module_dir(), log_level=logging.CRITICAL)
            html = renderer.render_name(plugin.TEMPLATE_NAME, data)
        for key in RETIRED_KEYS:
            self.assertNotIn(key, accessed)
        return html

    def test_hrd_reportable(self):
        html = self.render(hmf_results(
            hrd_call='HRD', hrd_text='Homologous Recombination Deficiency (HRD)'))
        self.assertIn('Paysage génomique', html)
        self.assertIn('Le statut des microsatellites était', html)
        self.assertIn('Cet échantillon présente des signatures compatibles avec', html)
        self.assertIn('Biomarqueur', html)
        self.assertIn('41e', html)

    def test_hrd_chord(self):
        html = self.render(hmf_results(
            hrd_call='Undetermined', hrd_text='sample has <50 indels',
            can_report_hrd=False, reason=glc.CHORD_REASON))
        self.assertIn('Le statut des microsatellites était', html)
        self.assertNotIn('Cet échantillon présente des signatures compatibles avec', html)
        # row text comes from hmf render.py, in English
        self.assertIn('HRD score could not be determined (reason: sample has <50 indels).', html)

    def test_msi_unknown(self):
        html = self.render(hmf_results(
            msi_call='UNKNOWN', msi_text='Unknown Microsatellite Instability Status'))
        self.assertIn('Le statut des microsatellites était', html)
        self.assertIn(
            'Microsatellite status could not be determined, as no somatic variants were detected',
            html
        )

    def test_unknown_hrd_reason_raises(self):
        with self.assertRaises(ValueError):
            self.render(hmf_results(
                hrd_call='Undetermined', can_report_hrd=False, reason='purity'))


if __name__ == '__main__':
    unittest.main()
