from setuptools import setup, find_packages

setup(
    name="djerba-i18n",
    version="1.0.0",
    package_dir={"": "src/lib"},
    packages=find_packages(where="src/lib"),
    package_data={
        "djerba_i18n.plugins.genomic_landscape_fr": ["*.html"],
        "djerba_i18n.plugins.case_overview_fr":     ["*.html"],
        "djerba_i18n.plugins.wgts.snv_indel_fr":    ["*.html"],
        "djerba_i18n.plugins.wgts.cnv_purple_fr":   ["*.html"],
    },
)
