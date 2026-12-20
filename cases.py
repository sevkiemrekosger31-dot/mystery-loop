"""Original two-person scripts. Camera cues are indexed by spoken beat."""
from copy import deepcopy

# Each line is a spoken turn, never narrated stage business. The same person
# owns the physical evidence across reverse angles until it leaves the scene.
CASES = {
    13: dict(
        title="My Ex Bought All 80 Seats to Ruin My Premiere",
        teaser="Eighty seats sold in one order. Minutes before her first screening, Zoe gets a text from her ex.",
        question="Would you have refunded him or found another way to show the film?",
        logline="An ex buys out Zoe's premiere to humiliate her. She turns the projector toward the parking lot and gives the crowd a free screening.",
        prop="phone", owner="woman",
        clues=[["BOX OFFICE", "80 seats", "One buyer"], ["MY EX", "Enjoy your", "empty theater."]],
        turns=[
            ("My ex bought all eighty seats.", "tense", "read", "Disbelief turning to anger on eighty. Say it in one breath."),
            ("For your first movie? I thought you two broke up.", "curious", "point", "Surprise, then a little embarrassed for asking."),
            ("We did. Read what he just sent me.", "whisper", "offer", "Low and close. Try to keep it together."),
            ("Enjoy your empty theater.", "tense", "listen", "Reading a cruel text aloud in quiet disbelief, without enjoying it."),
            ("Three years making this film, Max. Nobody gets to see it.", "sad", "nod", "Trying hard not to cry. Let the second sentence trail down."),
            ("Zoe, come up to the booth. Look outside.", "curious", "enter", "Call a friend over softly. A sudden lift on still."),
            ("They're waiting in the parking lot. Somebody brought popcorn!", "curious", "point", "Incredulous, a tiny smile as you discover the popcorn."),
            ("Remember where we showed our first home movie?", "gentle", "nod", "A familiar idea. Give her a chance to guess."),
            ("The garage door. Max, aim the projector outside.", "tense", "point", "Recognition, a quick beat, then a decisive command."),
            ("How's that? Can you see the picture on the wall?", "curious", "point", "Practical question with a little excitement."),
            ("Perfect. They're asking what a ticket costs.", "relief", "read", "Almost laughing with relief. Ask the last part lightly."),
            ("Tell them it's free. Somebody already paid for everybody.", "relief", "nod", "An understated joke with a grateful smile. Stress already."),
        ]),
    14: dict(
        title="My Boss Docked My Pay for a Shift I Never Missed",
        teaser="Nina lost a day's wages. A bus stop poster might be enough to get them back.",
        question="Would you confront the manager alone or bring the rest of the shift?",
        logline="A laundry worker docked for a supposed absence finds the owner's own time-stamped ad showing her at work and gets her missing wages.",
        prop="phone", owner="woman",
        clues=[["PAY STUB", "Friday: absent", "Minus $120"], ["FRIDAY LIVE", "8 AM to 4 PM", "Nina on duty"], ["PAYROLL", "Correction", "+$120"]],
        turns=[
            ("My boss docked me a hundred and twenty bucks.", "tense", "read"),
            ("Nina, why does Friday say absent?", "curious", "point"),
            ("I was here all day scrubbing lipstick off his shirts.", "sad", "nod"),
            ("Friday. Wasn't that when he filmed that laundry challenge?", "curious", "listen"),
            ("Yeah. His ad's on the bus shelter. Come see.", "tense", "enter"),
            ("See that little square? Scan it with your phone.", "gentle", "point"),
            ("It's his livestream. Wait, that's me in the corner.", "whisper", "read"),
            ("Eight in the morning till four. The whole shift.", "curious", "nod"),
            ("I just sent him the link. He's typing.", "tense", "offer"),
            ("What'd he say? Was it a payroll mistake?", "curious", "listen"),
            ("He fixed my check. Now he wants the video gone.", "relief", "read"),
            ("Save a copy. He still owes me for Friday.", "gentle", "point"),
        ]),
    15: dict(
        title="Why Was My Lost Suitcase on a Train Poster?",
        teaser="Ivy spots a drawing of her old suitcase on the train. Even the broken wheel is right.",
        question="What would you want back from a bag you lost years ago?",
        logline="A volunteer who draws lost luggage reunites an old classmate with the only recording of her mother's laugh.",
        prop="letter", owner="woman",
        clues=[["FOUND", "Red suitcase", "One wheel"], ["INSIDE", "One cassette", "Ivy turns 30"], ["CLAIMED", "After 6 years", "Thank you"]],
        turns=[
            ("Leon, why'd you draw my missing suitcase?", "tense", "read"),
            ("You recognize it? That poster's been up for years.", "curious", "point"),
            ("Red, one wheel. Mom dragged it across three states.", "sad", "nod"),
            ("Tell me one thing inside it. Something nobody could guess.", "gentle", "listen"),
            ("A cassette. I've been looking for it for six years.", "whisper", "offer"),
            ("Come over here. I volunteer at lost and found.", "gentle", "enter"),
            ("You draw everything that comes off these trains?", "curious", "point"),
            ("Just the things nobody claims. Ivy turns thirty. That yours?", "curious", "read"),
            ("Mom taped my birthday. You can hear her laughing.", "sad", "nod"),
            ("Here. You can take the poster down yourself.", "gentle", "offer"),
            ("Would you sign it first? I want to frame it.", "relief", "read"),
            ("Sure. Let me put that other wheel back on.", "relief", "nod"),
        ]),
    16: dict(
        title="They Put My Boss's Name on My Rescue Photo",
        teaser="Rosa's photo won the harbor contest under somebody else's name. A tiny reflection could change the result.",
        question="Would a private apology be enough if the wrong person won in public?",
        logline="Rosa proves her boss entered her work by showing the uncropped reflection of him posing in the rescue boat and her original file.",
        prop="phone", owner="woman",
        clues=[["HARBOR PRIZE", "First place", "Dale Kent"], ["ORIGINAL", "Uncropped", "Dale on deck"], ["CORRECTION", "First place", "Rosa Diaz"]],
        turns=[
            ("My boss won five hundred bucks with my photo.", "tense", "point"),
            ("The one you took from up here during the rescue?", "curious", "listen"),
            ("He cropped the left edge. My name was there.", "sad", "read"),
            ("Wait. What else did he cut out?", "whisper", "point"),
            ("The ferry window. Come down to the judging table.", "tense", "enter"),
            ("Rosa, show them your original. Zoom in on that glass.", "curious", "point"),
            ("That's a reflection of the boat. There's somebody on deck.", "curious", "read"),
            ("That's Dale. He's waving right at your camera.", "tense", "nod"),
            ("So how'd he take the picture from the lighthouse?", "tense", "offer"),
            ("They're checking your file. Look, the results just changed.", "gentle", "point"),
            ("Rosa Diaz. Can you take a picture of that?", "relief", "nod"),
            ("Sure. Want me to leave the edges in?", "relief", "read"),
        ]),
}

def build(n, finish, recent):
    data = deepcopy(CASES[n])
    turns = data.pop("turns")
    prop = data.pop("prop")
    owner = data.pop("owner")
    data["shots"] = [dict(line=line, actor="woman" if i%2==0 else "man",
                          mood=mood, move=move, prop=prop)
                     for i,(line,mood,move,*_) in enumerate(turns)]
    result = finish(data,n,recent)
    for i, (shot,turn) in enumerate(zip(result["shots"],turns)):
        if len(turn)==4:
            shot["delivery"] = "Conversational, consistent adult voice. "+turn[3]
        shot["holder"] = owner if n!=13 or i<5 else None
    return result
