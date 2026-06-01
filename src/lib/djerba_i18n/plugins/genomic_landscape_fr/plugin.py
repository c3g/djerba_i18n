"""fr-CA wrapper for djerba.plugins.genomic_landscape."""

import os
from djerba.plugins.genomic_landscape.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
