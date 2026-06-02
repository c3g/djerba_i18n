"""fr-CA wrapper for djerba.plugins.case_overview."""

import os
from djerba.plugins.case_overview.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
