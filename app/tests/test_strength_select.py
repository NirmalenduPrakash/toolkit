"""Pairing is by preset index, not filename suffix."""

from lib.presets import steering_concept, strength_row


def test_same_prompt_seed_across_happy_strengths():
    concept = steering_concept("happy")
    prompt = concept["prompt_id"]
    seed = concept["seed"]
    images = []
    for row in concept["strengths"]:
        assert concept["prompt_id"] == prompt
        assert concept["seed"] == seed
        images.append(row["image"])
    assert len(set(images)) == len(images)


def test_strength_row_lookup():
    concept = steering_concept("happy")
    assert strength_row(concept, 1)["alpha"] == 1
    assert strength_row(concept, 5.0)["alpha"] == 5
    suit = steering_concept("suit")
    assert strength_row(suit, 30)["alpha"] == 30
    assert strength_row(suit, 50)["alpha"] == 50
