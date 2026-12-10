"""fr-CA wrapper for hmf_djerba.plugins.hmf.wgts.cnv_purple."""

import os

import djerba_i18n.plugins.wgts.cnv_purple_fr as template_package
from djerba_i18n.localized import Localized
from djerba_i18n.merge import publish_fr
from hmf_djerba.plugins.hmf.wgts.cnv_purple.plugin import main as _Base


class main(Localized, _Base):

    def get_module_dir(self) -> str:
        # same template as wgts.cnv_purple_fr
        return os.path.dirname(os.path.abspath(template_package.__file__))

    @staticmethod
    def localize(data, missing=None):
        return publish_fr(data)
