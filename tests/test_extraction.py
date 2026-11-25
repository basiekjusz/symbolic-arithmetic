from symarith.extraction import INVALID, answer, expression


def test_final_numeral():
    assert answer("so the result is \\boxed{1A3}") == "1A3"
    assert answer("\\boxed{-42}.") == "-42"
    assert answer("**\\boxed{7F_{16}}**") == "7F"


def test_last_box_when_the_end_has_no_numeral():
    assert answer("\\boxed{12} and then some words.") == "12"
    assert answer("End with \\boxed{result}.") == INVALID
    assert answer("") == INVALID
    assert answer(None) == INVALID


def test_cut_off_repeated_box():
    assert answer("\\boxed{D14E34}\n\n\\boxed{D") == "D14E34"


def test_expression():
    assert expression("\\boxed{39 \\times 51}") == "39*51"
    assert expression("\\boxed{\\text{12} - 7}") == "12-7"
