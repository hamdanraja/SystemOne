from dummy_tools import (
    TOOLS, TOOL_BY_NAME, get_choice_criteria, get_laya_choice_criteria,
)


def test_registry_has_30_tools():
    assert len(TOOLS) == 30
    assert len(TOOL_BY_NAME) == 30


def test_every_tool_has_description():
    for item in get_choice_criteria():
        name, _, description = item.partition(" | ")
        assert name
        assert description


def test_laya_alias_still_works():
    assert get_laya_choice_criteria() == get_choice_criteria()
