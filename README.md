# djerba-i18n

French (fr-CA) translation of Djerba report sections, as a Djerba extension
package. Nothing in Djerba is modified: the wrappers inherit every plugin's
logic and override only where the template is looked up.

Built for reports generated from **GenPipes** output, on top of **Djerba** and
**hmf_djerba**.

## Requirements

- `djerba` == 1.13.0 (pinned by hmf_djerba)
- `hmf_djerba`
- Python >= 3.13 (required by hmf_djerba)

hmf_djerba is not optional. `genomic_landscape_fr` inherits from
`hmf.genomic_landscape`, which reads CHORD and PURPLE. The stock genomic
landscape reads HRDetect and msisensor instead.

`setup.py` does not declare `install_requires`, so install djerba and hmf_djerba
separately. djerba_mcgill is optional: only `ctdna_eligibility_fr` needs it, and
every other section works without it.

## Activation

```bash
export DJERBA_PACKAGES=djerba:hmf_djerba:djerba_i18n
export DJERBA_LOCALE=fr-CA
```

`DJERBA_LOCALE` must be set explicitly. There is no auto-detection of the system
locale, which is the safer default in a clinical setting.

Then use the `_fr` section names in the INI. A French report is otherwise the
same INI as the English one, with the same parameters:

```ini
[case_overview_fr]
[wgts.snv_indel_fr]
[wgts.cnv_purple_fr]          # only when PURPLE CNV data is available
[genomic_landscape_fr]
[treatment_options_fr_merger]
[gene_information_fr_merger]
[supplement.body]
```

`patient_info_fr` and `summary_fr` are also available; GenPipes does not write
those sections. `ctdna_eligibility_fr` is also available when djerba_mcgill is
installed.

If the report uses the hmf_djerba sections, use their French versions. The
parameters are the same as in the hmf sections:

```ini
[hmf.wgts.snv_indel_fr]       # instead of wgts.snv_indel_fr
[hmf.wgts.cnv_purple_fr]      # instead of wgts.cnv_purple_fr
[hmf.fusion_fr]
```

## How the wrappers work

Every Djerba plugin renders through `mako_renderer(self.get_module_dir())`, so
the template is looked up in the directory holding `plugin.py`. A wrapper
overrides that one method and ships the translated template beside it:

```python
class main(_Base):
    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
```

`configure`, `extract` and validation are inherited unchanged.
`genomic_landscape_fr` is the exception: it also post-processes `extract()` to
translate the biomarker text values, which are produced in Python rather than in
the template.

## genomic_landscape_fr input

`genomic_landscape_fr` takes the parameters of `hmf.genomic_landscape`
unchanged. `hrd_path` (the CHORD output) comes from the INI or from `path_info`
with workflow `hrDetect`, and `msi_file` from `path_info` with workflow
`purple`. When neither gives `hrd_path`, configuration fails.

Earlier versions inherited from djerba_mcgill's `genomic_landscape_mcgill`, which
has been removed. The changes against those versions are:

- There is no research mode without CHORD. The placeholder that stood in for a
  missing CHORD file is gone, so a report without a CHORD file can no longer be
  generated.
- The microsatellite sentence is always shown, as in the hmf template.
- The section has no ctDNA eligibility sentence. ctDNA eligibility is its own
  section, `ctdna_eligibility_fr` (below).

## ctdna_eligibility_fr

French version of the `ctdna_eligibility` section of djerba_mcgill. It inherits
`djerba_mcgill.plugins.ctdna_eligibility.plugin.main`, so `configure`, the
parameters (`ctdna_file`, or `path_info` with workflow `mrdetect_filter_only`),
the errors and the 4,000 SNV cutoff are the original ones. The INI section
takes the same parameters as `[ctdna_eligibility]`:

```ini
[ctdna_eligibility_fr]
```

It translates the section title, the sentence with the candidate SNV count and
the sentence for when the count is not available, plus the values `eligible`,
`ineligible` and `eligibility unknown` of `ctDNA_eligibility`. The other results
are unchanged. With `DJERBA_LOCALE=en`, or for a key without translation, the
text is English.

djerba_mcgill must be installed (it does not need to be in `DJERBA_PACKAGES`)
but only for this section, and it must be a version that contains the
`ctdna_eligibility` plugin (djerba_mcgill commit b9323a5). Its version number does not
tell: older copies and this one are both 0.1.0. Importing `djerba_i18n` or any
other plugin does not import it. Loading `ctdna_eligibility_fr` without a
suitable djerba_mcgill makes the loader raise `DjerbaLoadError`, whose own
`str()` is empty. The cause, an `ImportError` chained as `__cause__` and also
written to the loader's log line `Cannot load
djerba_i18n.plugins.ctdna_eligibility_fr.plugin: ...`, names djerba_mcgill and says
whether it is not installed or lacks `plugins.ctdna_eligibility`.

## Strings

Python dicts, not gettext: no `.po` compilation step, no external tooling, and
the catalogs stay diff-friendly and reviewable in a pull request. The volume is
around 80 keys per locale.

```
strings/en.py      authoritative base, full coverage
strings/fr_CA.py   translation
```

`locale.py` defines a per-key fallback chain, so a missing French key falls back
to English and a partial translation never breaks a report.

Keys are namespaced by the component that uses them: `section.*`, `col.*`,
`patient.*`, `treatment.*` are shared; `case_overview.*`, `snv_indel.*`, `cnv.*`,
`landscape.*` and `ctdna.*` belong to their plugin (`ctdna.*` to
`ctdna_eligibility_fr`; it replaces the former unused `landscape.ctdna_*`).

`format.py` holds locale-aware formatting that the string catalog cannot express
-- currently ordinals, since Djerba's `make_ordinal()` only produces English
suffixes and French needs `1er` / `2e`.

For long words in section titles, use `&shy;` (`&#8203;` after a slash). The
word is cut only when it does not fit in the title column.

## Naming rules Djerba imposes

Djerba infers the component type from the section-name suffix, so a wrapper
merger must keep `_merger` at the end:

- `treatment_options_fr_merger` -- correct
- `treatment_options_merger_fr` -- not recognised as a merger

Mergers also need a `merger_schema.json` in their module directory; the wrapper
carries a copy of the original, which does not change between locales.

Sub-namespaced plugins such as `wgts.snv_indel` need the matching package tree
with an `__init__.py` at every level.

## The appendix is not in this package

`supplement.body` resolves its templates from the `template_dir` INI parameter
rather than from `get_module_dir()`, so a wrapper plugin would ignore that
parameter and lose whatever branding it points at. The French appendix is
therefore a set of translated resources inside the supplement template
directory, selected by a suffix the template derives from `DJERBA_LOCALE`. One
was built as a wrapper plugin and removed for this reason.

## Adding a locale

1. `strings/<tag>.py` with a `STRINGS` dict, copied from `en.py` and translated.
2. A fallback chain entry in `locale.py`.
3. One wrapper directory per plugin, following the pattern above.
4. Register the new templates in `setup.py` under `package_data` -- a template
   that is not listed there is missing from an installed copy of the package,
   and the plugin fails only at render time.
5. Route the merge inputs, if the wrapped plugin publishes any. Djerba looks up
   each declared merger by its exact name, so a plugin that publishes under
   `treatment_options_merger` delivers nothing to a merger named
   `treatment_options_fr_merger`: the table renders empty and the only trace is
   a `No inputs found for merger` line in the log. `merge.py` handles this for
   fr-CA.

## What this does not translate

- Clinical data: gene names, variants, therapies, OncoTree codes.
- Strings built by Djerba utility classes rather than by a template. For
  example, the genomic landscape table rows that hmf_djerba's `render.py` builds
  stay in English: HRD when CHORD could not make a call ("HRD score could not be
  determined (reason: ...)") and MSI `UNKNOWN`.
- CHORD remarks that hmf_djerba does not recognise ("unrecognized CHORD remark
  ..."), which have no fixed text to translate.
- Any plugin without a wrapper here.
- Counts are written as `{n} option(s)`; there is no pluralisation system.

## Tests

`tests/` is not part of the installed package. The tests need djerba and
hmf_djerba installed, but no network, OncoKB or R. Run them against an installed
copy, from a directory outside the checkout:

```bash
python -m unittest discover -s <checkout>/tests
```

## Note on the generated HTML

Djerba's HTML targets conversion to a clinical PDF through wkhtmltopdf, not web
display: the CSS forces Arial, an 8.5in width and a medical-report column
layout. It looks dense in a browser, which is intended.
