# djerba-i18n

French (fr-CA) sections for Djerba reports. It is a Djerba extension package:
each French section reuses the logic of the original plugin and only swaps the
template, so Djerba itself is not modified.

We use it for reports made from GenPipes and oncoanalyser output.

## Requirements

- Python >= 3.13
- `djerba` 1.13.0 and `hmf_djerba` (tested with 0.0.5), installed separately
- `djerba_mcgill`, only for `ctdna_eligibility_fr`

## Usage

```bash
pip install .
export DJERBA_PACKAGES=djerba:hmf_djerba:djerba_i18n
export DJERBA_LOCALE=fr-CA     # required, the system locale is not used
```

In the INI, add `_fr` to the section names. Parameters stay the same as in the
English sections:

```ini
[case_overview_fr]
[hmf.wgts.snv_indel_fr]
[hmf.wgts.cnv_purple_fr]
[hmf.fusion_fr]
[hmf.genomic_landscape_fr]
[treatment_options_fr_merger]
[gene_information_fr_merger]
[supplement.body]
```

Also available: `wgts.snv_indel_fr`, `wgts.cnv_purple_fr`, `patient_info_fr`,
`summary_fr` and `ctdna_eligibility_fr`.

The appendix (`supplement.body`) is not part of this package. Point its
`template_dir` to a French copy of your appendix folder.

## French report from an English report

If you already have the English report, you can convert its JSON instead of
running `extract` again (no new OncoKB queries):

```bash
export DJERBA_LOCALE=fr-CA
python -m djerba_i18n.convert work/<report_id>_report.json fr.json --appendix <french_appendix_dir>
djerba.py render -j fr.json -o <out_dir> -p --no-archive
```

The command stops with `ERROR:` and writes nothing if a section has no French
version or a table does not match the English one. Values with no translation
stay in English and are listed as `WARNING:`.

## What stays in English

- Clinical data: genes, variants, therapies, OncoTree codes, OncoKB summaries.
- Text built by Djerba or hmf_djerba code instead of a template, for example
  some genomic landscape rows (HRD not determined, MSI `UNKNOWN`).
- Sections with no French version.

## Translations

The texts are plain Python dicts: `strings/en.py` is the reference and
`strings/fr_CA.py` the translation. A missing French key falls back to English,
so an incomplete translation does not break the report.

To add a section:

- Add a wrapper folder named like the original plugin plus `_fr`. Mergers must
  end in `_merger` (`treatment_options_fr_merger`) and keep their
  `merger_schema.json`.
- Add its templates to `package_data` in `setup.py`, or the installed package
  will miss them.
- Put any change to the `extract()` output in `localize()`, so the converter
  applies it too.

## Tests

The tests need djerba and hmf_djerba, but no network, OncoKB or R. Run them
against the installed package, from a folder outside the checkout:

```bash
python -m unittest discover -s <checkout>/tests
```
