"""fr-CA wrapper for djerba.plugins.wgts.snv_indel."""

import os

from djerba_i18n.localized import Localized
from djerba_i18n.merge import publish_fr
from djerba.plugins.wgts.snv_indel.plugin import main as _Base


class main(Localized, _Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    @staticmethod
    def localize(data, missing=None):
        return publish_fr(data)
