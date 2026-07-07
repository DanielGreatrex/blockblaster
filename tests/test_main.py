import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import main


def test_extra_life_threshold():
    assert main.should_award_extra_life(0) is False
    assert main.should_award_extra_life(1000) is True
    assert main.should_award_extra_life(2000) is True
    assert main.should_award_extra_life(1100) is False


def test_level_layout_fits_screen():
    level = main.Level(1, 800, 600)
    assert len(level.bricks) == 40
    assert all(brick.rect.right <= 800 for brick in level.bricks)
    assert all(brick.rect.bottom <= 600 for brick in level.bricks)
