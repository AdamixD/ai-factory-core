# Rule checks

Each `MUST` rule of the organisation's policies that applies to this backend has a test
here named with its ID (`test_GR_<DOM>_<NNN>_...`, ai-factory-core ADR-0016, ADR-0058). A
test checks the effective tool configuration or the behaviour; `fixtures/<ID>/invalid.py`
must fail the rule and `fixtures/<ID>/valid.py` must pass it. A comment with the ID is not
evidence. Do not weaken a test to make a change pass: change the code, or ask for an
exception through a product ADR.
