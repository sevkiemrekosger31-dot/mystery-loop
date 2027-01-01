# How to add a Short

MysteryLoop opens real, documented mysteries with one beam of light. FactShock shows how big, History Reborn how it happened, DarkPsychology how it works on you, KarmaVibe how it was built. **MysteryLoop shows what does not fit.** A video that can be told without a thing that does not fit belongs elsewhere.
Everything is drawn by our own code, spoken by a local voice and checked by tests. No paid service is used, and none may be added.

## 1. Nothing repeats (the most important rule)

YouTube pays nothing for channels whose videos look like one template with swapped words. The owner has asked for this rule himself.

- MysteryLoop's old stick-figure Shorts (`old/`) are over; take nothing from them.
- One case, one video, for ever. Every video opens a different object (`OBJECT`).
- Only two things come back in every video: the beam and the green clue. Everything else changes. Neighbours in `shorts/queue.json` differ in all six:
  1. `KIND`: sea, air, house, machine, theft, nature, code, city, object.
  2. `STATE`: solved, partly, open. Never two open ones in a row. Over ten videos about six are solved or mostly explained.
  3. Weather and colour world.
  4. Shape of the beam and where it enters (disc, slit, lantern cone, a window, a crack).
  5. `STORY`: `backwards` from what was found, `room by room`, `three explanations` where each clue kills one, `legend taken apart` line by line, `follow the object` through its owners, `you are inside` and work the machine, `the test` that settled it.
  6. First and last word, and the music mood.
- If two scripts could be laid over each other, rewrite one.

## 2. Choose the case

- A name or an object people know, or one impossible sentence. One place per story. It must be worth opening: a ship, a house, a machine, a hill, a lake.
- At least 50 years old, or about an object, a place, a sound or a code. No names in the exceptions (Gardner theft, Max Headroom, the stolen 727).
- No missing children, no murdered private people, no suspects by name, no living private person, nothing close to the news.
- Deaths: one calm sentence, no body, never as the hook.
- No ghosts, aliens, curses or conspiracies as a possible answer. A legend is told only to test it.
- Never: Dyatlov Pass, Sodder children, Circleville letters, Zodiac, Somerton Man, Hinterkaifeck, Flight 370, Black Dahlia, anything with a child.
- `SUBJECTS.md` has the list. Check the other channels before a new idea.

## 3. Research first

- Open the pages; a search snippet is not a source. Prefer the original report, museums, archives, universities, courts, the FBI, then encyclopedias.
- At least three facts with sources on at least two different pages, better four pages. Every number, date and name that is spoken or drawn needs one. List them in `SOURCES` as (what it proves, link).
- The voice says how sure it is: "the best explanation", "nobody has proved it", "the report says", "about". Never invent dialogue, thoughts or scenes nobody saw.
- `ABOUT` tells the case in three or four sentences, says what is known and what is not, and says when a drawing is simplified.

## 4. Write it to be heard

- **28 to 36 seconds, 80 to 100 words, 9 to 12 lines.** On the sister channels the Shorts under 34 seconds got a median of 392 views, the longer ones 79 (20 videos, 1 January 2027). The voice is slow and close; leave one pause of about half a second before the turn.
- The second line raises the stakes. It never explains where, when or who first: viewers leave at second 4 or 5. Put the year or the place inside a line that already tells something.
- To shorten a finished Short, replace a line by `('', None, 0)`: the numbers of the other lines stay valid.
- First line: at most 12 words, the object first, the contradiction inside it, starting within 0.12 s. No greeting, no "did you know", no question.
- Every line is a new picture and gives a reason to hear the next one. Plain words, short sentences, spoken American English.
- The viewer meets the clue in the very first picture, unlabelled, and hears why it matters only at the end. Then it turns green. Close at least one question in every video, also when the big one stays open.
- Give the details that make it real: the size, the hour, the thing on the table. One surprising exact detail is worth more than three adjectives.
- The last line says what is still open, or runs into the first line.
- `TITLE`: a statement of 5 to 10 words, name or object first, contradiction second. No "unsolved mystery", no "part", no question, no hashtag.
- Caption markup: `*word*` for the word that matters, `|` for a caption break, at most 6 words and about 32 letters per caption: longer ones are drawn smaller and are hard to read on a phone.

## 5. Draw it

- **Mist, not night.** The world is pale: fog, snow, rain, dust, early morning. A strong soft light behind the object, so that the silhouette reads at once on a phone. Night at most in one video of three, and never navy: green-black, violet-brown, storm grey.
- **The beam is the knife.** The object stays closed. Inside the hard-edged pool of light the wall is gone and the room is in full, warm colour. The beam moves on every line. `studio/beam.py`: `with beam(f, disc(x, y, r)):` or `slit(...)`, `cone(...)`, or any list of points; draw the whole inside in the block, only the lit part stays. The beam must be large: at least a third of the picture's width.
- Never the same picture twice in a row: change the view, the scale or the place of the beam on every line. In at least three lines leave the overall view and show one thing very large (a hand's breadth: a cord, a candle, a pump).
- **Green is the clue.** `CLUE` colours only the thing that does not fit, and only once it is explained. `clue(f, x, y, r, k)` puts a pulse behind it. Before that, the same thing is there in ordinary colours.
- `INK` for the cut faces of walls and hulls and for contours, with a thin `CHALK` edge. Flat, gouache-like areas, a dark contour that varies in weight. `fog(f, ...)` in three or four layers for depth (not `mist`, it can show an edge when it drifts), some behind the object, some in front, and `paper(f)` last.
- People are small, plain, seen from behind or as shadows. They show scale, never feelings. No realistic faces, no blood, no weapons, no logos, no famous paintings.
- `studio/cut.py` is the kit: `Art`, `f.art(...)`, `f.world()`, `f.track()`, `f.puffs`, `f.rain`, `f.fire`, `f.big` for a headline, `f.hud`, `f.label`, `f.tag`, `f.arrow`, `f.bloom`. Time everything from the lines: `f.k(line, delay, span)`, `f.since(line)`.
- The first frame shows the finished, strange picture, large, with two to four words in ink or chalk (y 230 to 480). Something moves in the first half second.
- Keep the caption strip free (y 1330 to 1460) and the lowest quarter free of anything important. Words never overlap words. Fill the frame.
- Cover: one closed object, very large, in pale mist, with one opening of light and the clue small inside it (not green yet, or barely). Two or three words in dark ink on the pale sky. No arrow, ring, stamp or question mark. All words between y 170 and 1750, because the channel page cuts 150 px off the top and the bottom.
- `sound(m)`: the real sounds of the place carry the mood (foghorn, pump, rope, projector, dripping), music stays under them. One sound belongs to the clue and is heard in the first second. Moods: deep, space, earth, time, desert, fire, night, machine, noir, carnival, clock, lounge, tension, dream, office, tide.

## 6. The file

`shorts/NAME.py` has `ID` (= NAME), `TOPIC`, `TITLE`, `ABOUT`, `TAGS`, `SOURCES`, `KIND`, `OBJECT`, `STATE`, `STORY`, `LINES` (caption, spoken version or None, pause after it), `draw(f)`, `cover(f)`, `sound(m)`. The oldest finished Short in `shorts/` shows how it is done. Copy its care, never its story, its picture or its order of scenes.

```sh
python -m pip install -r studio/requirements.txt       # needs ffmpeg, libcairo2, fontconfig, gcc
python -m studio.film shorts/NAME.py sheet             # look at every line, then fix, then look again
python -m studio.film shorts/NAME.py at 0 3.2 11       # full-size frames of the doubtful moments
python -m studio.film shorts/NAME.py cover
python -m studio.film shorts/NAME.py voice             # every line is spoken and heard back
python -m studio.film shorts/NAME.py make              # the whole video with all checks
python -m unittest tests.test_stock
python stock.py
```

Look at the pictures yourself. Fix overlapping words, empty halves, tiny subjects, things that float, and anything that contradicts the narration. Then add the name to `shorts/queue.json`.

No films before 18 January 2027. After that, 8 to 14 minutes, and only about a kind of case that already did well as a Short.

## 7. YouTube rules we follow

- [Repetitive and mass-produced content](https://support.google.com/youtube/answer/1311392) earns nothing. The whole channel is judged.
- [Advertiser-friendly content](https://support.google.com/youtube/answer/6162278): crime and tragedy calmly, in historical context, nothing graphic, also not in titles and covers.
- Titles and covers promise only what the video shows. The description names the sources, says whether the case is solved, and says that the voice is AI-generated and the pictures are drawings.
