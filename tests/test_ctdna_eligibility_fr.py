"""
Tests for the ctdna_eligibility_fr wrapper over djerba_mcgill's ctdna_eligibility.

djerba_mcgill is an optional dependency: the tests that need it are skipped when it
is not installed. They need no network, OncoKB or R. Run from a temporary directory
against the installed package:

    python -m unittest discover -s tests
"""

import configparser
import html
import importlib.util
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from djerba.core.configure import DjerbaConfigError
from djerba.core.loaders import plugin_loader
from djerba.core.workspace import workspace
from djerba.util.render_mako import mako_renderer

from djerba_i18n.strings import get_metric_text, get_strings
from djerba_i18n.strings import en, fr_CA



def _has_mcgill_ctdna():
    """True only when djerba_mcgill provides plugins.ctdna_eligibility"""
    try:
        return importlib.util.find_spec('djerba_mcgill.plugins.ctdna_eligibility') is not None
    except ModuleNotFoundError:
        return False


HAS_MCGILL = _has_mcgill_ctdna()
needs_mcgill = unittest.skipUnless(
    HAS_MCGILL, 'djerba_mcgill with plugins.ctdna_eligibility is not installed')

FR_NAME = 'ctdna_eligibility_fr'
BASE_NAME = 'ctdna_eligibility'
PACKAGES_FR = 'djerba:djerba_i18n'
PACKAGES_BOTH = 'djerba:djerba_mcgill:djerba_i18n'
CTDNA_KEYS = (
    'ctdna.title', 'ctdna.intro', 'ctdna.candidates', 'ctdna.assay',
    'ctdna.unavailable_intro', 'ctdna.unavailable_reason',
)
FR_VALUES = {
    'eligible': 'éligible',
    'ineligible': 'non éligible',
    'eligibility unknown': 'éligibilité inconnue',
}

if HAS_MCGILL:
    import djerba_mcgill.plugins.ctdna_eligibility.constants as cc
    from djerba_mcgill.plugins.ctdna_eligibility.plugin import main as base_main
    import djerba_i18n.plugins.ctdna_eligibility_fr.plugin as fr_plugin


def visible_text(markup):
    """text a reader sees: comments removed, entities decoded, whitespace collapsed"""
    markup = re.sub(r'<!--.*?-->', '', markup, flags=re.DOTALL)
    markup = re.sub(r'<[^>]*>', ' ', markup)
    markup = re.sub(r'\s+([.,:])', r'\1', re.sub(r'\s+', ' ', markup))
    return re.sub(r'\s+', ' ', html.unescape(markup)).strip()


def make_results(count, eligibility, can_report=True):
    """results in the shape of ctdna_eligibility extract() @283a545"""
    return {
        'results': {
            'can_report_ctdna': can_report,
            'ctDNA': {
                'ctDNA_candidate_sites': count,
                'ctDNA_eligibility': eligibility,
            },
        }
    }


CASES = {
    'eligible': make_results(4321, 'eligible'),
    'ineligible': make_results(120, 'ineligible'),
    'unknown': make_results(0, 'eligibility unknown', can_report=False),
}


class TestCatalogs(unittest.TestCase):
    """no djerba_mcgill needed"""

    def test_ctdna_keys_in_both_catalogs(self):
        for catalog in (en.STRINGS, fr_CA.STRINGS):
            for key in CTDNA_KEYS:
                self.assertIn(key, catalog)

    def test_landscape_ctdna_keys_renamed(self):
        for catalog in (en.STRINGS, fr_CA.STRINGS):
            self.assertFalse([k for k in catalog if k.startswith('landscape.ctdna')])

    def test_english_texts(self):
        self.assertEqual(en.STRINGS['ctdna.title'], 'ctDNA Eligibility')
        self.assertEqual(en.STRINGS['ctdna.intro'], 'This tumour had')

    def test_metric_text_entries_fr_ca(self):
        translations = get_metric_text('fr-CA')
        for value, expected in FR_VALUES.items():
            self.assertEqual(translations[value], expected)

    def test_metric_text_en_has_none(self):
        self.assertEqual(get_metric_text('en'), {})


class TestMissingMcgill(unittest.TestCase):
    """djerba_mcgill blocked in a fresh interpreter; works whether or not it is installed"""

    BLOCK = (
        "import sys\n"
        "class Block:\n"
        "    def find_spec(self, name, path=None, target=None):\n"
        "        if name == 'djerba_mcgill' or name.startswith('djerba_mcgill.'):\n"
        "            raise ModuleNotFoundError('blocked: ' + name, name=name)\n"
        "sys.meta_path.insert(0, Block())\n"
    )

    def run_code(self, code, packages=PACKAGES_FR):
        env = dict(os.environ, DJERBA_PACKAGES=packages)
        with tempfile.TemporaryDirectory() as tmp:
            return subprocess.run([sys.executable, '-c', self.BLOCK + code],
                                  capture_output=True, text=True, cwd=tmp, env=env)

    def test_other_plugins_import_and_load(self):
        code = (
            "import importlib, logging, tempfile\n"
            "import djerba_i18n\n"
            "import djerba_i18n.plugins.ctdna_eligibility_fr\n"
            "for m in ('case_overview_fr', 'patient_info_fr', 'summary_fr', 'hmf.genomic_landscape_fr',\n"
            "          'wgts.snv_indel_fr', 'wgts.cnv_purple_fr'):\n"
            "    importlib.import_module('djerba_i18n.plugins.' + m + '.plugin')\n"
            "from djerba.core.loaders import plugin_loader\n"
            "from djerba.core.workspace import workspace\n"
            "with tempfile.TemporaryDirectory() as tmp:\n"
            "    plugin_loader(log_level=logging.ERROR).load(\n"
            "        'hmf.genomic_landscape_fr', workspace(tmp, log_level=logging.ERROR))\n"
            "print('OK')\n"
        )
        out = self.run_code(code, 'djerba:hmf_djerba:djerba_i18n')
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), 'OK')

    def test_plugin_import_names_djerba_mcgill(self):
        code = (
            "try:\n"
            "    import djerba_i18n.plugins.ctdna_eligibility_fr.plugin\n"
            "except ImportError as err:\n"
            "    print(type(err).__name__, err, type(err.__cause__).__name__)\n"
        )
        out = self.run_code(code)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertTrue(out.stdout.startswith('ImportError '), out.stdout)
        self.assertIn('requires the optional package djerba_mcgill', out.stdout)
        self.assertIn('ModuleNotFoundError', out.stdout)

    def test_outdated_djerba_mcgill_message(self):
        # djerba_mcgill is importable but has no plugins.ctdna_eligibility
        code = (
            "import sys, types\n"
            "for name in ('djerba_mcgill', 'djerba_mcgill.plugins'):\n"
            "    m = types.ModuleType(name)\n"
            "    m.__path__ = []\n"
            "    sys.modules[name] = m\n"
            "try:\n"
            "    import djerba_i18n.plugins.ctdna_eligibility_fr.plugin\n"
            "except ImportError as err:\n"
            "    print(type(err).__name__, err, type(err.__cause__).__name__)\n"
        )
        env = dict(os.environ, DJERBA_PACKAGES=PACKAGES_FR)
        with tempfile.TemporaryDirectory() as tmp:
            out = subprocess.run([sys.executable, '-c', code],
                                 capture_output=True, text=True, cwd=tmp, env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('requires the optional package djerba_mcgill', out.stdout)
        self.assertIn('does not provide plugins.ctdna_eligibility', out.stdout)
        self.assertNotIn('not installed', out.stdout)
        self.assertIn('ModuleNotFoundError', out.stdout)

    def test_loading_section_fails_naming_djerba_mcgill(self):
        code = (
            "import logging, tempfile\n"
            "from djerba.core.loaders import DjerbaLoadError, plugin_loader\n"
            "from djerba.core.workspace import workspace\n"
            "with tempfile.TemporaryDirectory() as tmp:\n"
            "    try:\n"
            "        plugin_loader(log_level=logging.ERROR).load(\n"
            "            'ctdna_eligibility_fr', workspace(tmp, log_level=logging.ERROR))\n"
            "    except DjerbaLoadError as err:\n"
            "        print('DjerbaLoadError', err.__cause__)\n"
        )
        out = self.run_code(code)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertTrue(out.stdout.startswith('DjerbaLoadError '), out.stdout)
        self.assertIn('djerba_mcgill', out.stdout)
        self.assertIn('optional', out.stdout)


@needs_mcgill
class PluginTestBase(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='ctdna_eligibility_fr_')
        self.env = mock.patch.dict(os.environ, {'DJERBA_PACKAGES': PACKAGES_BOTH})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def load(self, name):
        loader = plugin_loader(log_level=logging.ERROR)
        return loader.load(name, workspace(self.tmp.name, log_level=logging.ERROR))

    def write(self, name, text):
        path = os.path.join(self.tmp.name, name)
        with open(path, 'w') as out:
            out.write(text)
        return path

    def write_path_info(self, workflows):
        """path_info.json of the workspace, as read by configure()"""
        self.write('path_info.json', json.dumps(workflows))

    def config(self, name, **params):
        cp = configparser.ConfigParser()
        cp.add_section(name)
        for key, value in params.items():
            cp.set(name, key, value)
        return cp

    def run_steps(self, name, **params):
        """configure and extract through the loader; returns (config, data)"""
        plugin = self.load(name)
        config = plugin.configure(self.config(name, **params))
        return config, plugin.extract(config)


@needs_mcgill
class TestStructure(PluginTestBase):

    def test_subclass_of_mcgill_main(self):
        self.assertTrue(issubclass(fr_plugin.main, base_main))

    def test_overrides_only_template_dir_and_extract(self):
        own = {k for k, v in fr_plugin.main.__dict__.items() if callable(v)}
        self.assertEqual(own, {'get_module_dir', 'extract'})
        for name in ('configure', 'specify_params', 'set_ctdna_file', 'render'):
            self.assertIs(getattr(fr_plugin.main, name), getattr(base_main, name))
        self.assertNotIn('TEMPLATE_NAME', fr_plugin.main.__dict__)
        self.assertNotIn('PLUGIN_VERSION', fr_plugin.main.__dict__)

    def test_template_in_module_dir(self):
        plugin = self.load(FR_NAME)
        expected = os.path.dirname(os.path.abspath(fr_plugin.__file__))
        self.assertEqual(plugin.get_module_dir(), expected)
        self.assertTrue(os.path.isfile(os.path.join(expected, base_main.TEMPLATE_NAME)))


@needs_mcgill
class TestLoaderContract(PluginTestBase):
    """IF-009: same behaviour as ctdna_eligibility for the same inputs"""

    def both(self, **params):
        base_config, base_data = self.run_steps(BASE_NAME, **params)
        fr_config, fr_data = self.run_steps(FR_NAME, **params)
        return base_config, base_data, fr_config, fr_data

    def check_same(self, **params):
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'en'}):
            base_config, base_data, fr_config, fr_data = self.both(**params)
        self.assertEqual(base_config[BASE_NAME], fr_config[FR_NAME])
        self.assertEqual(base_data['results'], fr_data['results'])
        self.assertEqual(set(base_data), set(fr_data))
        return base_data, fr_data

    def test_eligible(self):
        path = self.write('eligible.txt', '4000\n')
        base, fr = self.check_same(ctdna_file=path, attributes='research')
        self.assertEqual(fr['results']['ctDNA']['ctDNA_eligibility'], 'eligible')

    def test_ineligible_including_zero(self):
        for value in ('3999', '0'):
            path = self.write('count.txt', value + '\n')
            base, fr = self.check_same(ctdna_file=path, attributes='research')
            self.assertEqual(fr['results']['ctDNA']['ctDNA_eligibility'], 'ineligible')

    def test_research_without_file(self):
        self.write_path_info({cc.CTDNA_WORKFLOW: None})
        base, fr = self.check_same(attributes='research')
        self.assertFalse(fr['results']['can_report_ctdna'])
        self.assertEqual(fr['results']['ctDNA']['ctDNA_eligibility'], 'eligibility unknown')

    def test_fr_ca_translates_only_eligibility(self):
        path = self.write('count.txt', '4321\n')
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'en'}):
            _, base = self.run_steps(BASE_NAME, ctdna_file=path, attributes='research')
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'fr-CA'}):
            _, fr = self.run_steps(FR_NAME, ctdna_file=path, attributes='research')
        self.assertEqual(fr['results']['ctDNA']['ctDNA_eligibility'], 'éligible')
        self.assertEqual(fr['results']['ctDNA']['ctDNA_candidate_sites'], 4321)
        self.assertEqual(fr['results']['can_report_ctdna'], base['results']['can_report_ctdna'])
        fr['results']['ctDNA']['ctDNA_eligibility'] = 'eligible'
        self.assertEqual(fr['results'], base['results'])

    def test_same_errors_clinical_without_file(self):
        self.write_path_info({cc.CTDNA_WORKFLOW: None})
        for name in (BASE_NAME, FR_NAME):
            with self.assertRaises(RuntimeError):
                self.run_steps(name, attributes='clinical')

    def test_same_errors_bad_file(self):
        empty = self.write('empty.txt', '')
        text = self.write('text.txt', 'abc\n')
        for path in (empty, text):
            for name in (BASE_NAME, FR_NAME):
                with self.assertRaises(RuntimeError):
                    self.run_steps(name, ctdna_file=path, attributes='research')

    def test_same_error_path_info_without_workflow(self):
        self.write_path_info({'other_workflow': 'x'})
        for name in (BASE_NAME, FR_NAME):
            with self.assertRaises(DjerbaConfigError):
                self.run_steps(name, attributes='research')

    def test_render_through_loader_is_french(self):
        plugin = self.load(FR_NAME)
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'fr-CA'}):
            html_out = plugin.render(make_results(4321, 'éligible'))
        self.assertIn(fr_CA.STRINGS['ctdna.title'], html_out)


@needs_mcgill
class TestTranslationUnit(PluginTestBase):

    def extract_with(self, locale, value):
        plugin = self.load(FR_NAME)
        data = make_results(10, value)
        env = {'DJERBA_LOCALE': locale} if locale else {}
        with mock.patch.object(base_main, 'extract', return_value=data), \
                mock.patch.dict(os.environ, env):
            if not locale:
                os.environ.pop('DJERBA_LOCALE', None)
            return plugin.extract(None)['results']['ctDNA']['ctDNA_eligibility']

    def test_fr_ca_translates_the_three_values(self):
        for value, expected in FR_VALUES.items():
            self.assertEqual(self.extract_with('fr-CA', value), expected)

    def test_en_and_unset_unchanged(self):
        for value in FR_VALUES:
            self.assertEqual(self.extract_with('en', value), value)
            self.assertEqual(self.extract_with(None, value), value)

    def test_value_without_entry_unchanged(self):
        self.assertEqual(self.extract_with('fr-CA', 'something else'), 'something else')


@needs_mcgill
class TestTemplate(PluginTestBase):

    def render(self, name, data):
        plugin = self.load(name)
        renderer = mako_renderer(plugin.get_module_dir(), log_level=logging.CRITICAL)
        return renderer.render_name(plugin.TEMPLATE_NAME, data)

    def test_fr_ca_render(self):
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'fr-CA'}):
            with_count = visible_text(self.render(FR_NAME, make_results(4321, 'éligible')))
            ineligible = visible_text(self.render(FR_NAME, make_results(120, 'non éligible')))
            unknown = visible_text(self.render(
                FR_NAME, make_results(0, 'éligibilité inconnue', can_report=False)))
        s = fr_CA.STRINGS
        self.assertIn(s['ctdna.title'], with_count)
        self.assertIn('{0} 4,321 {1} éligible {2}'.format(
            s['ctdna.intro'], s['ctdna.candidates'], s['ctdna.assay']), with_count)
        self.assertIn('{0} 120 {1} non éligible {2}'.format(
            s['ctdna.intro'], s['ctdna.candidates'], s['ctdna.assay']), ineligible)
        self.assertIn(visible_text('{0} éligibilité inconnue{1}'.format(
            s['ctdna.unavailable_intro'], s['ctdna.unavailable_reason'])), unknown)
        self.assertIn(" : le nombre", s['ctdna.unavailable_reason'])
        for text in (with_count, ineligible, unknown):
            self.assertNotIn(en.STRINGS['ctdna.title'], text)
            self.assertNotIn(en.STRINGS['ctdna.intro'], text)
            self.assertNotIn('candidate somatic', text)

    def test_english_equals_base_render(self):
        # INV-001: visible text with en and with no locale equals ctdna_eligibility
        for env in ({'DJERBA_LOCALE': 'en'}, {}):
            with mock.patch.dict(os.environ, env):
                if not env:
                    os.environ.pop('DJERBA_LOCALE', None)
                for data in CASES.values():
                    self.assertEqual(visible_text(self.render(FR_NAME, data)),
                                     visible_text(self.render(BASE_NAME, data)))

    def test_missing_key_falls_back_per_key(self):
        # INV-002: only the removed fragment is English
        trimmed = {k: v for k, v in fr_CA.STRINGS.items() if k != 'ctdna.title'}
        with mock.patch.dict(os.environ, {'DJERBA_LOCALE': 'fr-CA'}), \
                mock.patch.object(fr_CA, 'STRINGS', trimmed):
            text = visible_text(self.render(FR_NAME, make_results(4321, 'éligible')))
        self.assertIn(en.STRINGS['ctdna.title'], text)
        self.assertIn(fr_CA.STRINGS['ctdna.intro'], text)
        self.assertIn(fr_CA.STRINGS['ctdna.assay'], text)


class TestPackaging(unittest.TestCase):

    def test_setup_registers_template(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, '..', 'setup.py')) as setup_file:
            setup_text = setup_file.read()
        self.assertIn('"djerba_i18n.plugins.ctdna_eligibility_fr": ["*.html"]', setup_text)
        self.assertNotIn('install_requires', setup_text)
        self.assertNotIn('extras_require', setup_text)

    @needs_mcgill
    def test_installed_template_present(self):
        module_dir = os.path.dirname(os.path.abspath(fr_plugin.__file__))
        self.assertTrue(os.path.isfile(
            os.path.join(module_dir, 'ctdna_eligibility_template.html')))


if __name__ == '__main__':
    unittest.main()
