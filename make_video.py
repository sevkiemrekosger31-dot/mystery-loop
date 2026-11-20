    base = Image.alpha_composite(
        base, dark_mask
    )

    choices = [
        f'A - {story["choice_a"]}',
        f'B - {story["choice_b"]}',
        "What would YOU do? Comment A or B."
    ]

    final_overlay = overlay(
        "YOUR CHOICE?",
        badge,
        choices
    )

    base = Image.alpha_composite(
        base, final_overlay
    )

    final_image = ASSETS / (
        stem + "_choice.png"
    )

    base.convert("RGB").save(
        final_image
    )

    choice_clip = ASSETS / (
        stem + "_choice.mp4"
    )

    render_choice(
        final_image,
        choice_clip,
        seconds=6
    )

    clips.append(choice_clip)

    # Combine video scenes.
    concatenate(
        clips, raw_video
    )

    actual_raw_duration = duration(
        raw_video
    )

    # Fit long episodes before producing the soundtrack, preserving all dialogue.
    fitted_video = ASSETS / (stem + "_fitted.mp4")
    video_for_mix, speed = fit_video_duration(
        raw_video, fitted_video, target_seconds=84.0
    )
    adjusted_duration = duration(video_for_mix)
    if not 45 <= adjusted_duration <= 90:
        raise RuntimeError(
            f"Video duration outside 45-90 seconds: {adjusted_duration:.1f}s"
        )
    adjusted_scene_times = [
        (scene, start / speed, seconds / speed)
        for scene, start, seconds in scene_times
    ]

    # Generate original music and effects.
    seed = int(
        hashlib.sha256(
            stem.encode()
        ).hexdigest()[:8],
        16
    )

    if soundtrack.exists() and abs(duration(soundtrack) - adjusted_duration) > 0.15:
        soundtrack.unlink()

    make_soundtrack(
        scenes,
        adjusted_scene_times,
        adjusted_duration,
        soundtrack,
        seed
    )

    # Mix narrator + background music.
    mix_cinematic_audio(
        video_for_mix,
        soundtrack,
        target
    )

    actual = duration(target)

    if not 45 <= actual <= 90:
        raise RuntimeError(
            f"Final video duration invalid: {actual:.1f}s"
        )

    metadata = {
        "title": story["title"],
        "description": story["description"],
        "pinned_comment": story.get(
            "pinned_comment", ""
        ),
        "duration": actual,
        "soundtrack": "Original synthesized mystery score",
        "music_level": MUSIC_LEVEL,
        "audio_ducking": True,
        "video_file": str(target)
    }

    metadata_path = OUT / (
        stem + "_metadata.json"
    )

    metadata_path.write_text(
        json.dumps(
            metadata,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("=" * 50)
    print("MYSTERY LOOP VIDEO COMPLETE")
    print("VIDEO:", target)
    print("DURATION:", round(actual, 2))
    print("ORIGINAL MUSIC: ENABLED")
