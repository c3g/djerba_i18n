"""fr-CA wrapper for hmf_djerba.plugins.hmf.fusion."""

import os

from djerba_i18n.merge import publish_fr
from hmf_djerba.plugins.hmf.fusion.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    def extract(self, config):
        return publish_fr(super().extract(config))
