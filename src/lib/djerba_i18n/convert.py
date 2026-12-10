"""
Conversion of the JSON of an English Djerba report to the fr-CA sections.

The French report is then drawn from that JSON by `djerba.py render`, with no second
extract() and so no new OncoKB queries:

    DJERBA_LOCALE=fr-CA python -m djerba_i18n.convert <en.json> <fr.json> [--appendix <dir>]

Each section is renamed to its fr-CA version and goes through that version's
localize(), as its extract() would have done. Anything unexpected is an error and no
output is written: a missing JSON key, a section or merger without fr-CA version, or
merger rows lost on the way. A value with no translation stays in English and is
reported as a warning.
"""

import argparse
import copy
import importlib
import json
import sys

import djerba.core.constants as core_constants

from djerba_i18n.locale import get as get_locale
from djerba_i18n.localized import translate
from djerba_i18n.merge import FR_MERGERS
from djerba_i18n.strings import get_metric_text

SUPPLEMENT = 'supplement.body'
TEMPLATE_DIR = 'template_dir'
CASE_OVERVIEW = 'case_overview_fr'
CASE_OVERVIEW_VALUES = ('assay_description', 'primary_cancer', 'site_of_biopsy')


class ConversionError(Exception):
    pass


def french_section(name: str):
    """Return the fr-CA plugin class of an English section."""
    module = 'djerba_i18n.plugins.{0}_fr.plugin'.format(name)
    try:
        return importlib.import_module(module).main
    except ModuleNotFoundError as err:
        if err.name and module.startswith(err.name):
            raise ConversionError('section [{0}] has no fr-CA version'.format(name)) from err
        raise


def merger_rows(plugins: dict, merger: str) -> int:
    return sum(len(p[core_constants.MERGE_INPUTS].get(merger, [])) for p in plugins.values())


def check(data: dict) -> dict[str, int]:
    """Check the JSON keys the conversion uses; return the rows of each merger."""
    for key in (core_constants.PLUGINS, core_constants.MERGERS, core_constants.CONFIG):
        if key not in data:
            raise ConversionError('no {0} in the report JSON'.format(key))
    for name, plugin in data[core_constants.PLUGINS].items():
        for key in (core_constants.RESULTS, core_constants.MERGE_INPUTS):
            if key not in plugin:
                raise ConversionError('no {0} in section [{1}]'.format(key, name))
    for merger in data[core_constants.MERGERS]:
        if merger not in FR_MERGERS:
            raise ConversionError('merger [{0}] has no fr-CA version'.format(merger))
    return {m: merger_rows(data[core_constants.PLUGINS], m) for m in data[core_constants.MERGERS]}


def localize_sections(plugins: dict, missing: list[str] | None) -> tuple[dict, dict[str, str]]:
    """Return the fr-CA sections and the English to fr-CA name of each one."""
    names = dict(FR_MERGERS)
    out = {}
    for name, plugin in plugins.items():
        if name != SUPPLEMENT:
            section = french_section(name)
            names[name] = name + '_fr'
            if hasattr(section, 'localize'):
                plugin = section.localize(plugin, missing)
        out[names.get(name, name)] = plugin
    return out, names


def translate_case_overview(plugins: dict) -> None:
    if CASE_OVERVIEW in plugins:
        results = plugins[CASE_OVERVIEW][core_constants.RESULTS]
        for key in CASE_OVERVIEW_VALUES:
            if key in results:
                results[key] = translate(results[key], get_metric_text())


def convert(data: dict, appendix: str | None = None, missing: list[str] | None = None) -> dict:
    """Return a copy of an English report JSON with the fr-CA sections, mergers and values."""
    rows = check(data)
    out = copy.deepcopy(data)
    plugins, names = localize_sections(out[core_constants.PLUGINS], missing)
    out[core_constants.PLUGINS] = plugins
    out[core_constants.MERGERS] = {FR_MERGERS[m]: v for m, v in out[core_constants.MERGERS].items()}
    out[core_constants.CONFIG] = {names.get(s, s): v for s, v in out[core_constants.CONFIG].items()}
    for merger, n in rows.items():
        n_fr = merger_rows(plugins, FR_MERGERS[merger])
        if n_fr != n:
            raise ConversionError('[{0}] has {1} rows in English and {2} in fr-CA'.format(FR_MERGERS[merger], n, n_fr))
    translate_case_overview(plugins)
    if appendix is not None:
        if SUPPLEMENT not in plugins:
            raise ConversionError('no [{0}] section for the appendix'.format(SUPPLEMENT))
        plugins[SUPPLEMENT][core_constants.RESULTS][TEMPLATE_DIR] = appendix
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog='python -m djerba_i18n.convert',
                                     description='English Djerba report JSON to the fr-CA sections')
    parser.add_argument('json_in')
    parser.add_argument('json_out')
    parser.add_argument('--appendix', help='template_dir of the French appendix')
    args = parser.parse_args(argv)
    if get_locale() == 'en':
        print('ERROR: DJERBA_LOCALE is not a French locale', file=sys.stderr)
        return 1
    missing: list[str] = []
    try:
        with open(args.json_in, encoding='utf-8') as in_file:
            data = convert(json.load(in_file), args.appendix, missing)
    except (ConversionError, OSError, ValueError) as err:
        print('ERROR: {0}'.format(err), file=sys.stderr)
        return 1
    for value in dict.fromkeys(missing):
        print("WARNING: no fr-CA text for '{0}'".format(value), file=sys.stderr)
    with open(args.json_out, 'w', encoding='utf-8') as out_file:
        json.dump(data, out_file)
    return 0


if __name__ == '__main__':
    sys.exit(main())
