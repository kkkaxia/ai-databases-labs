"""Similarity measures on pictures with a known answer."""

import numpy as np
import pytest

from aidb import images


@pytest.fixture
def stripes():
    """Left half red, right half blue."""
    picture = np.zeros((224, 224, 3), np.uint8)
    picture[:, :112, 0] = 200
    picture[:, 112:, 2] = 200
    return picture


@pytest.mark.parametrize("measure", images.MEASURES.values(), ids=images.MEASURES)
def test_a_picture_is_most_similar_to_itself(measure, stripes):
    assert measure(stripes, stripes) == pytest.approx(1)


def test_mirroring_changes_pixels_and_keeps_colours(stripes):
    mirrored = images.CHANGES["mirrored"][1](stripes)
    assert images.pixel_cosine(stripes, mirrored) == 0
    assert images.colour_overlap(stripes, mirrored) == pytest.approx(1)


def test_grey_square_is_similar_only_before_centring(stripes):
    grey = np.full_like(stripes, 128)
    assert images.pixel_cosine(stripes, grey) == pytest.approx(1 / 3**0.5)  # one channel of three is lit
    lighter = images.brighten(stripes, 30)
    assert images.pixel_cosine(stripes, lighter) < 1
    assert images.centred_cosine(stripes, lighter) == pytest.approx(1)


def test_brightening_stops_at_white():
    assert images.brighten(np.array([0, 100, 250], np.uint8), 60).tolist() == [60, 160, 255]


def test_square_keeps_the_middle():
    wide = np.zeros((100, 300, 3), np.uint8)
    wide[:, 100:200] = 255
    assert images.square(wide).shape == (224, 224, 3)
    assert images.square(wide).min() == 255


def test_otsu_separates_two_levels():
    picture = np.full((20, 20, 3), 60, np.uint8)
    picture[5:10, 5:10] = 180
    mask = images.otsu(picture)
    assert set(np.unique(mask)) == {0, 255}
    assert (mask[..., 0] == 255).sum() == 25


def test_nearest_finds_the_original(stripes):
    library = {"stripes": stripes, "upright": np.rot90(stripes).copy()}
    assert images.nearest(images.noisy(stripes), library, images.pixel_cosine) == "stripes"
