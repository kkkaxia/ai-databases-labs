# Lab 3: picture similarity

Preparing pictures for a network, changing them, and measuring how much a picture still resembles the original.

![A portrait next to its blurred copy, a grey square, a cat and its mirror image, with similarities 0.99, 0.82, 0.80 and 0.70](figure.png)

## What came out

Cosine similarity of two pictures written as long vectors of pixels, mean over seven photos:

| Change | Similarity |
|---|---:|
| CLAHE | 0.99 |
| blur 7x7 | 0.98 |
| median 5x5 | 0.98 |
| brighter by 40 | 0.97 |
| noise | 0.96 |
| turned by 25 degrees | 0.83 |
| mirrored | 0.82 |
| Otsu, black and white | 0.81 |
| shifted by 30 pixels | 0.80 |

- The first version concluded that moving pixels and Otsu's threshold lower the similarity most, and a median filter, a
  light blur or a small change of brightness hardly at all. This is confirmed.
- What it missed: 0.82 is not a high value. A plain grey square scores as much against the portrait, because all pixel values are
  positive. A cat gets 0.80 and the mirrored portrait only 0.70.
- The portrait is not typical. For 3 of the 7 photos (portrait, galaxies, tissue) some other photo is closer than the mirror image. For the
  other four (cat, coffee, rocket, retina) the mirror image is closer.

## Finding the original

Each of the seven photos is changed in nine ways, and every changed copy looks for its original among the seven.

| Measure | Pixels in place (42 copies) | Pixels moved (21 copies) | Together (63) |
|---|---:|---:|---:|
| pixel cosine | 41 | 15 | 56 |
| the same after subtracting the mean | 42 | 16 | 58 |
| shared part of colour histograms | 34 | 21 | 55 |

The totals are within noise: 63 searches among seven photos are too few to choose a winner. The two middle columns do show a pattern.
Colours survive a shift or a mirror image, and pixel values survive noise and a change of brightness.

## Code

[`images.py`](../../src/aidb/images.py), run with `python labs/03_images/run.py`. The photos come with
[scikit-image](https://scikit-image.org/docs/stable/api/skimage.data.html).
