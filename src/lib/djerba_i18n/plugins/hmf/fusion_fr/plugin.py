"""fr-CA wrapper for hmf_djerba.plugins.hmf.fusion."""

import os

from djerba_i18n.localized import Localized
from djerba_i18n.merge import publish_fr
from hmf_djerba.plugins.hmf.fusion.plugin import main as _Base


class main(Localized, _Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    @staticmethod
    def localize(data, missing=None):
        return publish_fr(data)
