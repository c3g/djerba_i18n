"""fr-CA wrapper for djerba.plugins.summary."""

import os
from djerba.plugins.summary.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
