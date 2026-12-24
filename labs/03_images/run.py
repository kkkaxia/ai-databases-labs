"""Lab 3: preparing pictures and measuring how similar they are.

python labs/03_images/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from aidb import images, report
from aidb import style as kz

HERE = Path(__file__).parent
SUBJECT = "portrait"


def similarity_after_changes(photos: dict[str, np.ndarray]) -> dict[str, dict[str, float]]:
    """Mean similarity of a changed photo to its original, over all photos."""
    return {
        change: {
            name: float(np.mean([measure(photo, function(photo)) for photo in photos.values()]))
            for name, measure in images.MEASURES.items()
        }
        for change, (_, function) in images.CHANGES.items()
    }


def search(photos: dict[str, np.ndarray]) -> dict[str, dict[str, int]]:
    """How often a changed photo finds its own original among all photos."""
    result = {}
    for name, measure in images.MEASURES.items():
        score = {"in place": 0, "moved": 0}
        for in_place, function in images.CHANGES.values():
            hits = sum(images.nearest(function(photo), photos, measure) == title for title, photo in photos.items())
            score["in place" if in_place else "moved"] += hits
        result[name] = score
    return result


def nearest_other(photos: dict[str, np.ndarray]) -> dict[str, dict]:
    """For every photo: similarity to its mirror image, and to the most similar of the other photos."""
    result = {}
    for title, photo in photos.items():
        others = {name: other for name, other in photos.items() if name != title}
        name = images.nearest(photo, others, images.pixel_cosine)
        result[title] = {
            "mirrored": images.pixel_cosine(photo, images.CHANGES["mirrored"][1](photo)),
            "nearest_other": images.pixel_cosine(photo, others[name]),
            "name": name,
        }
    return result


def main() -> None:
    kz.use()
    photos = images.photos()
    photo = photos[SUBJECT]
    shown = {
        "blurred": images.CHANGES["blur 7x7"][1](photo),
        "plain grey": np.full_like(photo, 128),
        "a cat": photos["cat"],
        "mirrored": images.CHANGES["mirrored"][1](photo),
    }
    to_subject = {name: images.pixel_cosine(photo, image) for name, image in shown.items()}

    fig, axes = plt.subplots(1, 5, figsize=(12.5, 3), gridspec_kw={"wspace": 0.07})
    kz.picture(axes[0], photo, "photo", dark=False)
    for ax, (name, image) in zip(axes[1:], shown.items(), strict=True):
        kz.picture(ax, image, name)
        ax.set_xlabel(f"{to_subject[name]:.2f}", fontsize=22, fontweight="semibold", color=kz.INK, labelpad=8)
    axes[0].set_xlabel("similarity\nto the photo", fontsize=12, color=kz.MUTED, labelpad=8)
    kz.heading(
        fig,
        "Pixel by pixel, the portrait is closer to a cat than to its own mirror image",
        "Cosine similarity of pixel values. Even a plain grey square scores higher than the mirrored photo.",
        x=axes[0].get_position().x0,
        y=0.97,
    )
    kz.save(fig, HERE / "figure.png")
    others = nearest_other(photos)
    report.save(
        HERE,
        {
            "photos": len(photos),
            "similarity_to_the_portrait": to_subject,
            "mirror_image_and_nearest_other_photo": others,
            "photos_closer_to_another_photo": sum(o["nearest_other"] > o["mirrored"] for o in others.values()),
            "mean_similarity_after_a_change": similarity_after_changes(photos),
            "searches": {
                "in place": sum(in_place for in_place, _ in images.CHANGES.values()) * len(photos),
                "moved": sum(not in_place for in_place, _ in images.CHANGES.values()) * len(photos),
            },
            "own_original_found": search(photos),
        },
    )


if __name__ == "__main__":
    main()
