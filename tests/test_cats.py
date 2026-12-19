from planner.cats import CAT_IMAGES, cat_image_path


def test_cat_images_cover_each_screen_role_and_are_bundled():
    assert CAT_IMAGES == {
        "ask": "cat-pleading.png",
        "celebration": "cat-celebrating.png",
        "date": "cat-calendar.png",
        "time": "cat-clock.png",
        "activity": "cat-picnic.png",
        "food": "cat-eating.png",
        "summary": "cat-couple.png",
        "decline": "cat-sad.png",
    }
    assert all(cat_image_path(role).is_file() for role in CAT_IMAGES)
