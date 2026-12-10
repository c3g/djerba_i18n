# djerba-i18n

French (fr-CA) version of Djerba report sections. It is a Djerba extension
package and it does not modify Djerba: each wrapper inherits the logic of its
plugin and only changes where the template is looked up.

We use it for reports from **GenPipes** and **oncoanalyser** output, with
**Djerba** and **hmf_djerba**.

## Requirements

- `djerba` == 1.13.0 (pinned by hmf_djerba)
- `hmf_djerba` (tested with 0.0.5)
- Python >= 3.13 (required by hmf_djerba)

hmf_djerba is required. `hmf.genomic_landscape_fr` inherits from
`hmf.genomic_landscape`, which reads CHORD and PURPLE. The genomic landscape of
stock Djerba reads HRDetect and msisensor, and it has no French version for now.

`setup.py` has no `install_requires`, so djerba and hmf_djerba are installed
separately. djerba_mcgill is optional, only `ctdna_eligibility_fr` needs it.

## Activation

```bash
export DJERBA_PACKAGES=djerba:hmf_djerba:djerba_i18n
export DJERBA_LOCALE=fr-CA
```

`DJERBA_LOCALE` has to be set. The system locale is not used.

In the INI, use the section names with `_fr`. The rest of the INI is the same
as for the English report, with the same parameters:

```ini
[case_overview_fr]
[wgts.snv_indel_fr]
[wgts.cnv_purple_fr]          # only when PURPLE CNV data is available
[hmf.genomic_landscape_fr]
[treatment_options_fr_merger]
[gene_information_fr_merger]
[supplement.body]
```

`patient_info_fr` and `summary_fr` also exist (GenPipes does not write these
sections). `ctdna_eligibility_fr` works when djerba_mcgill is installed.

If the report uses the hmf_djerba sections, use their French versions. The
parameters are the same as in the hmf sections:

```ini
[hmf.wgts.snv_indel_fr]       # instead of wgts.snv_indel_fr
[hmf.wgts.cnv_purple_fr]      # instead of wgts.cnv_purple_fr
[hmf.fusion_fr]
```

## How the wrappers work

Djerba plugins render with `mako_renderer(self.get_module_dir())`, so the
template is taken from the folder of `plugin.py`. The wrapper overrides only
this method and has the translated template in its own folder:

```python
class main(_Base):
    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
```

`configure`, `extract` and the validation come from the original plugin.
When the French section needs to change the output of `extract()` (biomarker
texts made in Python, inputs for the French mergers), the wrapper uses the
`Localized` mixin and puts that change in `localize()`. Wrappers do not define
their own `extract()`, so the converter below does the same changes.

## French report from an English report JSON

To get the French report without a second `extract()` (no new OncoKB queries),
convert the JSON of the English report and render it:

```bash
export DJERBA_LOCALE=fr-CA
python -m djerba_i18n.convert work/<report_id>_report.json fr.json --appendix <French appendix>
djerba.py render -j fr.json -o <out_dir> -p --no-archive
```

Each section is renamed to its `_fr` version and goes through its `localize()`.
The fixed values of the case overview (`Whole genome sequencing (WGS)`,
`Unknown`) are translated; `--appendix` sets `template_dir` of `supplement.body`.
If a JSON key is missing, a section or merger has no French version, or the rows
of a table are not the same as in English, the command stops with `ERROR:` and
exit code 1, and writes nothing. A value with no translation stays in English
and is reported with `WARNING:`.

## hmf.genomic_landscape_fr input

Same parameters as `hmf.genomic_landscape`. `hrd_path` (CHORD output) comes
from the INI or from `path_info` with workflow `hrDetect`, and `msi_file` from
`path_info` with workflow `purple`. If there is no `hrd_path`, configure fails.

## ctdna_eligibility_fr

French version of the `ctdna_eligibility` section of djerba_mcgill. It inherits
from `djerba_mcgill.plugins.ctdna_eligibility.plugin.main`, so `configure`, the
parameters (`ctdna_file`, or `path_info` with workflow `mrdetect_filter_only`),
the errors and the cutoff of 4,000 SNVs are the original ones. The INI section
has the same parameters as `[ctdna_eligibility]`:

```ini
[ctdna_eligibility_fr]
```

It translates the title, the sentence with the number of candidate SNVs, the
sentence when this number is not available, and the values `eligible`,
`ineligible` and `eligibility unknown` of `ctDNA_eligibility`. Other results do
not change. With `DJERBA_LOCALE=en`, or for a key with no translation, the text
is in English.

djerba_mcgill must be installed for this section (not in `DJERBA_PACKAGES`),
with the `ctdna_eligibility` plugin (commit b9323a5; the version number is 0.1.0
in old copies too, so it does not help). Without it the loader raises
`DjerbaLoadError`, and the reason is in the log line
`Cannot load ...ctdna_eligibility_fr.plugin`.

## Strings

The texts are Python dicts, not gettext. There is no `.po` step or other tool,
and a change in the texts is easy to review in a pull request. Each locale has
about 120 keys.

```
strings/en.py      authoritative base, full coverage
strings/fr_CA.py   translation
```

`locale.py` has a fallback per key: if a French key is missing, the English
text is used, so a translation that is not complete does not break the report.

Keys start with the component that uses them. `section.*`, `col.*`, `patient.*`
and `treatment.*` are shared; `case_overview.*`, `snv_indel.*`, `cnv.*`,
`fusion.*`, `landscape.*` and `ctdna.*` are for their plugin.

`format.py` has formatting that depends on the locale and can not be done with
the strings. For now only ordinals: Djerba's `make_ordinal()` gives English
suffixes, and in French it is `1er` / `2e`.

For long words in section titles, use `&shy;` (`&#8203;` after a slash). The
word is cut only when it does not fit in the title column.

## Naming rules of Djerba

Djerba knows the type of component from the end of the section name, so a
merger wrapper has to end with `_merger`:

- `treatment_options_fr_merger` -- correct
- `treatment_options_merger_fr` -- not recognised as a merger

Mergers also need a `merger_schema.json` in their folder. The wrapper has a copy
of the original one, it is the same in all locales.

Plugins with sub-names, like `wgts.snv_indel`, need the same folder tree with
an `__init__.py` in each level.

## The appendix is not in this package

`supplement.body` takes its templates from the `template_dir` parameter of the
INI, not from `get_module_dir()`. A wrapper would ignore this parameter and
lose the branding of that folder. So the French appendix is in the template
folder itself: translated resources selected with `DJERBA_LOCALE`, or a separate
French folder given in `template_dir`.

## Adding a locale

1. `strings/<tag>.py` with a `STRINGS` dict, copied from `en.py` and translated.
2. The fallback for the new locale in `locale.py`.
3. One wrapper folder for each plugin, like above.
4. The new templates in `package_data` of `setup.py`. If a template is not there,
   it is missing in the installed package and the plugin fails only when the
   report is rendered.
5. The merge inputs, if the plugin publishes some. Djerba looks for each merger
   by its exact name, so a plugin that publishes under `treatment_options_merger`
   gives nothing to `treatment_options_fr_merger`. The table is empty and the
   only sign is a `No inputs found for merger` line in the log. For fr-CA this is
   done in `merge.py`.

## What is not translated

- Clinical data: gene names, variants, therapies, OncoTree codes.
- Texts made by Djerba classes and not by a template. For example, the rows
  of the genomic landscape table made by `render.py` of hmf_djerba stay in
  English: HRD when CHORD can not make a call ("HRD score could not be
  determined (reason: ...)") and MSI `UNKNOWN`.
- CHORD remarks that hmf_djerba does not know ("unrecognized CHORD remark
  ..."), they have no fixed text to translate.
- Plugins with no wrapper here.
- Counts are written as `{n} option(s)`, there is no plural handling.

## Tests

`tests/` is not in the installed package. The tests need djerba and hmf_djerba
installed, but not network, OncoKB or R. Run them with the installed package,
from a folder outside the checkout:

```bash
python -m unittest discover -s <checkout>/tests
```

## Note on the HTML

The HTML of Djerba is made for the PDF (wkhtmltopdf), not for a browser: the CSS
uses Arial, a width of 8.5in and the columns of a medical report. In a browser
it looks dense, this is normal.
