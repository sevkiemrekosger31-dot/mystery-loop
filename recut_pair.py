"""Directed replacements for two specific, still unpublished queue entries."""
import json
from pathlib import Path

import loop_queue as queue
from cinema import story, check, pipeline

ORIGINAL = {
    21: '926d51a7f9107cfce142d64d9e7b7f2f65135be3f080c7622f92490a23fc0446',
    22: '6433212bee545c2e708a794a093fa2b60efbb256452223706479e0d8a1cd6aaa'
}

# Each pair shares a vocal take when it is one running sentence.
# Each shot has explicit actor, current holder, gesture and expression.
FILMS = {
 21: (dict(
    title="Zoe Nearly Fired Max. His Train Ticket Cleared Him.",
    teaser="Six hundred dollars vanished from Zoe’s bakery. Her best friend’s name was on the refund slip.",
    question="Would you have checked the ticket before confronting Max?",
    logline="Zoe suspects Max of stealing from her bakery. His scanned ticket places him on a nonstop train when the money vanished. The bakery camera shows her brother using Max’s code.",
    lead="woman",prop="ticket"),
    [['CASH REFUND','MAX   8:12 AM','$600'],['EXPRESS','SCANNED','7:42 AM'],['BAKERY','CASH RETURNED','$600']],
    [
     ('w','w','read','shock','Zoe nearly fired Max','over six hundred missing dollars.'),
     ('w','w','point','mad','Her bakery register showed','a cash refund under his code.'),
     ('w','w','inspect','doubt','Eight twelve yesterday morning.','Only Max knew the code. Or so she thought.'),
     ('m','m','reveal','worry','On the platform, he pulled','a folded ticket from his pocket.'),
     ('m','m','hand','still','He handed it to Zoe.','“Check when they scanned it.”'),
     ('w','w','walk','doubt','They boarded the same express','he’d taken the day before.'),
     ('w','w','reveal','shock','Scanned on board at seven forty-two.','Half an hour before the refund.'),
     ('w','w','point','worry','The first stop was Boston,','ninety minutes down the line.'),
     ('w','w','read','fear','She opened the bakery camera','on her phone and rewound.'),
     ('w','w','inspect','shock','Her brother punched in Max’s code','and pocketed the cash.'),
     ('w','w','open','still','By evening, he’d returned every dollar.','Zoe still owed Max something.'),
     ('w','w','hand','worry','She returned his ticket.','“I should’ve asked you first.”')
    ]),
 22: (dict(
    title="Joel Needed an Alibi. His Cousin Handed Him Her Phone.",
    teaser="Joel really was on the pier with his cousin. One detail on Nina’s cracked phone changed her answer.",
    question="When would you have shown Joel the date?",
    logline="Joel wants his cousin Nina to confirm a fishing trip to his girlfriend. The question came yesterday, when he secretly met his ex. Nina refuses to cover for him and Joel admits it.",
    lead='man',prop='phone'),
    [['CLAIRE','Is Joel','with you?'],['YESTERDAY','APR 3','7:15 PM'],['SENT TO CLAIRE','I saw my ex.','I lied.']],
    [
     ('w','w','open','worry','Nina showed Joel a text','from his girlfriend Claire. “Is Joel with you?”'),
     ('m','w','point','grin','He laughed and pointed','at their fishing spot on the pier.'),
     ('m','w','react','smile','“Of course I am.','Send her a picture.”'),
     ('w','w','reveal','doubt','His cousin Nina tilted','her cracked phone toward him.'),
     ('w','w','react','doubt','“What did you tell Claire','about last night?”'),
     ('m','w','walk','worry','At the lighthouse, Joel stopped.','Nina handed him the phone.'),
     ('m','m','read','shock','April third. Seven fifteen.','Today was the fourth.'),
     ('m','m','inspect','fear','Claire had texted while','he was having dinner with his ex.'),
     ('m','m','react','worry','He’d told Claire he was','out fishing with Nina.'),
     ('w','m','point','mad','“You can use my phone.','You can’t use my name.”'),
     ('m','m','open','still','“Claire, it’s Joel. I saw my ex. I lied.”','Joel pressed send.'),
     ('m','m','hand','worry','He handed Nina her phone.','This time, she answered Claire’s call.')
    ])
}

def recut(n):
    info,clues,rows=FILMS[n]
    names={'w':'woman','m':'man'}
    data=dict(info,beats=[dict(focus=names[who],action=act,mood=mood,a=a,b=b)
                          for who,owner,act,mood,a,b in rows])
    for name,card in zip(('opening','discovery','outcome'),clues):
        data[name]=dict(zip(('heading','top','bottom'),card))
    film=story.prepare(data,n,[])
    shots=film['shots']
    for i,(who,owner,action,*_) in enumerate(rows):
        for j in (2*i,2*i+1):
            shots[j]['owner']=names[owner]
            if j%2 and action=='hand':
                other='man' if owner=='w' else 'woman'
                shots[j].update(owner=other,focus=other,action='inspect')
    def angle(i,**changes):shots[i].update(changes)
    if n==21:
        for i in range(6):angle(i,prop='letter')
        for i in range(16,22):angle(i,prop='phone')
        angle(3,show='both',focus='man')
        angle(5,show='reaction',focus='man',owner=None)
        angle(7,show='insert',detail='EXPRESS')
        angle(9,show='both',focus='man',action='react',speaker=True)
        angle(11,show='both',action='read')
        angle(13,owner=None,action='react')
        angle(15,show='insert',detail='BOS  9:12 AM')
        angle(17,show='insert',detail='8:12 AM')
        angle(19,show='reaction',owner=None,mood='shock')
        angle(21,show='both',focus='man',mood='worry')
        angle(23,focus='woman',action='react',mood='worry',speaker=True)
    else:
        film['cracked']=True
        angle(3,show='both')
        angle(4,owner=None,speaker=True)
        angle(5,show='both',speaker=True)
        angle(7,show='insert',detail='CLAIRE')
        angle(8,owner=None,speaker=True)
        angle(9,show='both',speaker=True)
        angle(11,show='both',focus='woman',action='hand')
        angle(13,show='insert',detail='TODAY   APR 4')
        angle(15,owner=None,action='react')
        angle(17,show='both',focus='woman',mood='mad')
        angle(18,speaker=True)
        angle(19,owner=None,speaker=True)
        angle(21,show='action',action='read')
        angle(23,action='read',mood='still')
    for i,s in enumerate(shots):
        if s['show']=='insert':story.card_text(s['detail'],'insert')
        if s['action']=='hand' and s['show']!='reaction':
            assert s['owner']==s['focus'] and s['owner']!=shots[i+1]['owner']
    return film

def main(n):
    state=queue.load()
    if state['pending'] or [x['n'] for x in state['ready']]!=[21,22]:
        raise RuntimeError('Queue has moved')
    old=state['ready'][n-21]
    if old['sha256']!=ORIGINAL[n]:
        raise RuntimeError('Different cut')
    check.check(old,'original')
    original=json.loads(Path('original/story.json').read_text())
    film=recut(n)
    for field in ('n','format','cast','rooms','prop','theme','topic','voice','lead'):
        if json.dumps(film[field])!=json.dumps(original[field]):
            raise RuntimeError('Changed '+field)
    from cinema.audio import record
    raw=record(film)
    paired=sum(x is None for x in raw)
    if paired<5:raise RuntimeError('Too few continuous takes')
    print('Continuous takes',paired)
    pipeline.render(film,raw)
    item=json.loads(Path('render/item.json').read_text())
    if item['sha256']==old['sha256']:raise RuntimeError('Expected a new cut')
    check.check(item,'render')

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]))
