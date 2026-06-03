"""fr-CA wrapper for djerba.plugins.supplement.body."""

import os
from djerba.plugins.supplement.body.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
