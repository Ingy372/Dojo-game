# Checking tools for the kata clean-up (Dec 17 2026)

Small scripts used while matching a kata video to its written steps. Run with the tracking Python.

- `events.py <track.json>`: lists hand landings and kick peaks with their times (where to put the marks).
- `strip.py <track.json> <video> <t0> <t1> <step> <out>`: film strip of the video with the time on each picture.
- `zoom.py <track.json> <video> <out.jpg> <t> <t> ...`: close-ups of the video at the given times.
- `beatsheet.py <stills dir> <curves.json> <steps.json> <out.jpg>`: the hero at every written position.
- `big.py <stills dir> <curves.json> <out.jpg> <beat,beat,...>`: large pictures of chosen positions.
- `seq.py <stills dir> <out.jpg> <first frame> <last frame> <step> [S|SW]`: the hero frame by frame.
- `slide.py <curves.json>`: how far each foot travels along the floor while it is down (sliding), and where.
