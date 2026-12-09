"""fr-CA wrapper for hmf_djerba.plugins.hmf.wgts.cnv_purple."""

import os

import djerba_i18n.plugins.wgts.cnv_purple_fr as template_package
from djerba_i18n.merge import publish_fr
from hmf_djerba.plugins.hmf.wgts.cnv_purple.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        # same template as wgts.cnv_purple_fr
        return os.path.dirname(os.path.abspath(template_package.__file__))

    def extract(self, config):
        return publish_fr(super().extract(config))
