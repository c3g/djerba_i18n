"""
Delivery of merge inputs to the fr-CA mergers.

Plugins publish their merge inputs under the stock merger names, and Djerba
looks up each declared merger by that exact name. A report that declares
[treatment_options_fr_merger] instead of [treatment_options_merger] therefore
receives nothing, and the only trace is a line in the log:

    WARNING: No inputs found for merger: treatment_options_fr_merger

The therapy and gene tables come out empty, and the report is otherwise valid.

Djerba never looks up a key whose merger is not declared in the INI, so the
wrappers publish under both names and the same plugin data serves an English
report, a French one, or a report that declares both.
"""

import djerba.core.constants as core_constants

FR_MERGERS = {
    'treatment_options_merger': 'treatment_options_fr_merger',
    'gene_information_merger':  'gene_information_fr_merger',
}


def publish_fr(data: dict) -> dict:
    """Copy merge inputs from the stock merger names onto their fr-CA names."""
    inputs = data.get(core_constants.MERGE_INPUTS)
    if not inputs:
        return data
    for stock, translated in FR_MERGERS.items():
        if stock in inputs and translated not in inputs:
            inputs[translated] = inputs[stock]
    return data
