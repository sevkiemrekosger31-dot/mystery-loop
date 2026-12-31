"""The spare key. All art, props, blocking and dialogue are original."""
def lighthouse(stage,finish):
    dialogue=[
        ("Dad's key just opened a lighthouse. He sold insurance.",'tense','point'),
        ("Ellis, look. There's a little red tag. Number seven.",'curious','read'),
        ("Seven. Every Friday, he'd disappear at seven.",'sad','nod'),
        ("He always said he had one more appointment.",'gentle','listen'),
        ("Mae, come upstairs. I found his old radio show on tape.",'curious','enter'),
        ("Press play. That's Dad... reading a bedtime story.",'whisper','point'),
        ("Hang on. I know that ridiculous pirate accent.",'relief','nod'),
        ("Look at the logbook. Friday nights, seven o'clock.",'curious','read'),
        ("For all the kids whose parents were out fishing?",'gentle','offer'),
        ("Every week. Tonight's the first Friday since we lost him.",'sad','nod'),
        ("We're on in a minute. How's your pirate voice?",'gentle','offer'),
        ("Ahoy, little sailors. Where did we leave off?",'relief','nod')]
    shots=[dict(line=line,actor='woman' if i%2 else 'man',mood=mood,move=move,room=stage(10,i),prop='key')
           for i,(line,mood,move) in enumerate(dialogue)]
    s=finish(dict(title="Dad Sold Insurance. Why Did His Key Open a Lighthouse?",
          logline="A brass key marked seven leads two siblings to their late father's secret Friday radio show.",
          teaser="Ellis and Mae recognize a voice on the lighthouse radio. Their father never told them about his Friday appointments.",
          question="Which story would you read for the first broadcast?",shots=shots),10,[])
    for i,shot in enumerate(s['shots']):
        shot['delivery'] = [
          'Genuine disbelief. A dry, small downward aside on insurance.',
          'Intrigued, showing your brother a tiny detail. Give seven a little lift.',
          'Something just clicked. Think aloud, let the second seven fall.',
          'Gently imitate a familiar excuse. A hint of a smile.',
          'In a hurry, calling back down the stairs, then listen.',
          'A soft, stunned hush as you recognize him. Leave the words space.',
          'A surprised breath of laughter through grief on ridiculous.',
          'You found the answer. Slow down on the time.',
          'A quiet question that you almost answer yourself.',
          'A catch of breath after week. Steady yourself on the last words.',
          'Tentatively make your sister smile. A pause after minute.',
          'Warm playful pirate greeting to children, then back to a tender natural smile.'
        ][i]+" Intimate American movie dialogue. Keep your usual voice. No extra sounds."
        if i in (0,1,4):shot['fx']='key' if i<2 else 'wood'
        if i==7:shot['fx']='paper'
    return s

def bookstore(stage,finish):
    rows=[
        ("Our bookstore closed. Why's it texting me?",'curious','read'),
        ("That's the shop number. Who's still paying for it?",'tense','point'),
        ("Look. Another one. 'Leon, bring the blue notebook.'",'whisper','offer'),
        ("Wait. Your grandma used to write in blue notebooks.",'curious','read'),
        ("Ivy, Dad's truck is in the alley. Come on.",'tense','enter'),
        ("Listen. They're moving books back in through the delivery door.",'whisper','listen'),
        ("Dad said we couldn't afford to keep this place.",'sad','point'),
        ("It's your dad using the shop phone. Open his photo.",'gentle','offer'),
        ("Grandma's list. Why's it on a deed?",'sad','read'),
        ("Those are the readers she let pay her back later.",'gentle','nod'),
        ("They bought the shop together? All of them?",'curious','read'),
        ("Better find that notebook. You've got some thank-yous to write.",'relief','nod')]
    shots=[dict(line=line,actor='woman' if i%2 else 'man',mood=mood,move=move,room=stage(11,i),prop='phone') for i,(line,mood,move) in enumerate(rows)]
    return finish(dict(title="Grandma Let Them Pay Later. Today They Came Back.",
            logline="An old bookshop ledger leads two classmates to the readers who bought the store to keep it open.",
            teaser="A message from a shuttered bookshop sends Leon and Ivy to the delivery door with an unusual request.",
            question="Which bookstore do you wish you could bring back?",shots=shots),11,[])
