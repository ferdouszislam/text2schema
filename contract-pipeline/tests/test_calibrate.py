import pytest

from t2s.eval.calibrate import calibrated


def test_calibrated_weights_each_stratum_by_its_size() -> None:
    # 100 items: 20 known correct, 60 judge passes (9 of 10 labels correct), 20 judge fails
    # (1 of 4 labels correct): (20 + 60 * 0.9 + 20 * 0.25) / 100 = 0.79
    est, lo, hi = calibrated([(60, [True] * 9 + [False]), (20, [True] + [False] * 3)], 20, 100)
    assert est == pytest.approx(0.79)
    assert 0.5 < lo < est < hi <= 0.95  # small samples give a wide interval


def test_calibrated_has_no_interval_when_the_labels_agree() -> None:
    assert calibrated([(50, [True] * 5), (30, [False] * 5)], 10, 100) == (0.6, 0.6, 0.6)


def test_calibrated_refuses_a_stratum_with_no_label() -> None:
    with pytest.raises(ValueError):
        calibrated([(50, [])], 0, 100)
    with pytest.raises(ValueError):
        calibrated([(90, [True])], 20, 100)
