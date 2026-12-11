from bot.session import adjust_level


def test_level_moves_one_step_at_the_thresholds():
    assert adjust_level("N3", 85) == "N3+"
    assert adjust_level("N3", 84.9) == "N3"
    assert adjust_level("N3", 60) == "N3"
    assert adjust_level("N3", 59.9) == "N3-"


def test_level_stays_inside_the_range():
    assert adjust_level("N1", 100) == "N1"
    assert adjust_level("N4", 0) == "N4"


def test_no_scores_keeps_level():
    assert adjust_level("N2", None) == "N2"
