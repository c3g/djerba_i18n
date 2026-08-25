"""
fr-CA wrapper for djerba.plugins.patient_info.

Inherits all logic from the original plugin unchanged.
Only get_module_dir() is overridden so that mako_renderer
finds the translated template in this package's directory
instead of the upstream one.
"""

import os
from djerba.plugins.patient_info.plugin import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
