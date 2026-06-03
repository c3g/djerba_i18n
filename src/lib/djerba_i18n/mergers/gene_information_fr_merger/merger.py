"""fr-CA wrapper for djerba.mergers.gene_information_merger."""

import os
from djerba.mergers.gene_information_merger.merger import main as _Base


class main(_Base):

    def get_module_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))
