# djerba-i18n

French (fr-CA) translation of Djerba report sections, as a Djerba extension
package. Nothing in Djerba is modified: the wrappers inherit every plugin's
logic and override only where the template is looked up.

Built for reports generated from **GenPipes** output, on top of **Djerba** and
**djerba_mcgill**.

## Requirements

- `djerba` >= 1.12.0
- `djerba_mcgill`

djerba_mcgill is not optional. `genomic_landscape_fr` inherits from
`genomic_landscape_mcgill`, which reads CHORD and PURPLE -- the files GenPipes
produces. The stock genomic landscape reads HRDetect and msisensor instead, and
fails on GenPipes input.

## Activation

```bash
export DJERBA_PACKAGES=djerba:djerba_mcgill:djerba_i18n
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
those sections.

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
`patient.*`, `treatment.*` are shared; `case_overview.*`, `snv_indel.*`, `cnv.*`
and `landscape.*` belong to their plugin.

`format.py` holds locale-aware formatting that the string catalog cannot express
-- currently ordinals, since Djerba's `make_ordinal()` only produces English
suffixes and French needs `1er` / `2e`.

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
- Strings built by Djerba utility classes rather than by a template -- for
  example the HRD and MSI "not reportable" messages in the genomic landscape.
- Any plugin without a wrapper here.
- Counts are written as `{n} option(s)`; there is no pluralisation system.

## Note on the generated HTML

Djerba's HTML targets conversion to a clinical PDF through wkhtmltopdf, not web
display: the CSS forces Arial, an 8.5in width and a medical-report column
layout. It looks dense in a browser, which is intended.
