"""fr-CA wrapper for djerba.plugins.wgts.snv_indel."""

import os
from djerba.plugins.wgts.snv_indel.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
