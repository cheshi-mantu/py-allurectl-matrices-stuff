import allure
from conftest import _should_fail

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de api tests to this project")
@allure.label("layer","api")
@allure.label("os","linux")
@allure.label("jira","AD-1")
@allure.title("Assert a tuple poco 001 001")
def test_unit_always_passing_001():
    with allure.step("Arrange some stuff before we get crakin'"):
        pass
    with allure.step("Arrange some more stuff before we get crakin'"):
        assert not _should_fail(), "Failure due to reason EVEN"
        with allure.step("Arrange some more substep stuff before we get crakin'"):
            assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 223"):
        assert not _should_fail(), "Failure due to reason EVEN"
    with allure.step("Assert 123 versus 223"):
        assert not _should_fail(), "Failure due to reason ODD"
        with allure.step("Assert 123 versus 223"):
            assert not _should_fail(), "Failure due to reason ODD"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-2")
@allure.tag("regress")
@allure.title("Assert a tuple poco 002 001")
def test_unit_always_passing_002():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason EVEN"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason EVEN"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-3")
@allure.title("Assert a tuple poco 003 001")
def test_unit_always_passing_003():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-4")
@allure.title("Assert a tuple poco 004 001")
def test_unit_always_passing_004():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason EVEN"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-5")
@allure.title("Assert a tuple poco 005 001")
def test_unit_always_passing_005():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason EVEN"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-6")
@allure.title("Assert a tuple poco 006 001")
def test_unit_always_passing_006():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.title("Assert a tuple poco 007 001")
def test_unit_always_passing_007():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-7")
@allure.title("Assert a tuple poco 008 001")
def test_unit_always_passing_008():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-9")
@allure.title("Assert a tuple poco 009 001")
def test_unit_always_passing_009():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"

@allure.feature("allure results upload from a pipeline")
@allure.story("un poco de e2e tests to this project")
@allure.label("layer","e2e")
@allure.label("os","linux")
@allure.label("jira","AD-10")
@allure.title("Assert a tuple poco 010 001")
def test_unit_always_passing_010():
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"
    with allure.step("Assert 123 versus 123"):
        assert not _should_fail(), "Failure due to reason ODD"

