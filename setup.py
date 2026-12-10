from setuptools import setup, find_packages

setup(
    name="djerba-i18n",
    version="1.1.0",
    python_requires=">=3.13",
    license="GPL-3.0",
    package_dir={"": "src/lib"},
    packages=find_packages(where="src/lib"),
    package_data={
        "djerba_i18n.plugins.hmf.genomic_landscape_fr": ["*.html"],
        "djerba_i18n.plugins.ctdna_eligibility_fr": ["*.html"],
        "djerba_i18n.plugins.patient_info_fr":       ["*.html"],
        "djerba_i18n.plugins.summary_fr":            ["*.html"],
        "djerba_i18n.plugins.case_overview_fr":     ["*.html"],
        "djerba_i18n.plugins.wgts.snv_indel_fr":    ["*.html"],
        "djerba_i18n.plugins.wgts.cnv_purple_fr":                ["*.html"],
        "djerba_i18n.plugins.hmf.fusion_fr":                     ["*.html"],
        "djerba_i18n.mergers.treatment_options_fr_merger":        ["*.html", "*.json"],
        "djerba_i18n.mergers.gene_information_fr_merger":         ["*.html", "*.json"],
    },
)
