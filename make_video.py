        else:line=candidate
    if line:lines.append(line)
    return lines

def overlay(text, badge, choice=None):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    font=ImageFont.truetype(FONT,57); small=ImageFont.truetype(FONT,38)
    badgefont=ImageFont.truetype(FONT,38)
    col={'red':'#d6293e','blue':'#2260d0','gold':'#c49a32'}.get(badge[0],'#d6293e')
    d.rounded_rectangle((105,95,975,170),radius=24,fill=col)
    d.text((540,133),badge[1],font=badgefont,anchor='mm',fill='white')
    lines=wrap(d,text,font,925)
    while len(lines)>4 and font.size>36:
        font=ImageFont.truetype(FONT,font.size-4);lines=wrap(d,text,font,925)
    lineheight=font.size+17
    y=1370-(len(lines)*lineheight)//2
    d.rounded_rectangle((42,y-28,1038,y+len(lines)*lineheight+30),radius=25,fill=(0,0,0,180))
    for line in lines:
        d.text((540,y),line,font=font,anchor='mt',fill='white',stroke_width=2,stroke_fill='black');y+=lineheight
    if choice:
        d.rounded_rectangle((65,1510,1015,1820),radius=30,fill=(5,9,22,220))
        y=1535
        for msg in choice:
            for line in wrap(d,msg,small,870):
                d.text((540,y),line,font=small,anchor='mt',fill='white');y+=52
            y+=9
    return im

def generate_image(prompt, filename):
    if filename.exists(): return
    result=client.images.generate(model=os.getenv('IMAGE_MODEL','gpt-image-1-mini'),prompt=prompt,size='1024x1536')
    b64=result.data[0].b64_json
    if not b64: raise RuntimeError('Image API returned no base64 image')
    im=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGB')
    ImageOps.fit(im,(1080,1920),method=Image.Resampling.LANCZOS).save(filename,quality=91)

def speak(text, filename):
    if filename.exists(): return
    with client.audio.speech.with_streaming_response.create(model=os.getenv('TTS_MODEL','tts-1'),voice=os.getenv('TTS_VOICE','onyx'),input=text,response_format='mp3') as response:
        response.stream_to_file(filename)

def length(path):
    p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(path)],capture_output=True,text=True,check=True)
    return float(p.stdout.strip())

def main():
    if len(sys.argv)<2: raise SystemExit('Usage: python make_video.py STORY.json|ARTIFACT.zip')
    story=load(sys.argv[1]); scenes=story['scenes']; num=int(story['series_number']); part=int(story['part']);total=int(story['total_parts'])
    stem=f'series_{num:03d}_part_{part:02d}'; target=OUT/(stem+'.mp4')
    badgecolor=story.get('badge_color','red');badge=(badgecolor,f'SERIES {num:03d}  ·  PART {part}/{total}')
    # Each narration is timed to actual speech; do not cut words.
    clips=[]; durations=[]
    for i,scene in enumerate(scenes,1):
        print(f'Scene {i}/{len(scenes)}',flush=True)
        digest=hashlib.sha256((scene['prompt']+stem).encode()).hexdigest()[:14]
        image=ASSETS/f'{stem}_{i:02d}_{digest}.jpg';audio=ASSETS/f'{stem}_{i:02d}.mp3'
        generate_image(scene['prompt'],image)
        speak(scene['vo'],audio)
        dur=max(float(scene.get('seconds',5)),length(audio)+0.45)
        caption=overlay(scene.get('caption') or scene['vo'],badge)
        ov=ASSETS/f'{stem}_{i:02d}_overlay.png';caption.save(ov)
        clip=ASSETS/f'{stem}_{i:02d}_clip.mp4'
        frames=int(dur*25)
        zoom=f"zoompan=z='min(zoom+0.00028,1.09)':d={frames}:s=1080x1920:fps=25"
        run('ffmpeg','-y','-loglevel','error','-loop','1','-i',str(image),'-i',str(ov),'-i',str(audio),'-filter_complex',f'[0:v]{zoom}[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-t',str(dur),'-c:v','libx264','-preset','veryfast','-crf','23','-c:a','aac','-ar','44100','-movflags','+faststart',str(clip))
        clips.append(clip);durations.append(dur)
    # Add final viewer choice card (not spoken); it counts toward the runtime.
    final=ASSETS/f'{stem}_choice.png'
    base=Image.open(ASSETS/f'{stem}_{len(scenes):02d}_{hashlib.sha256((scenes[-1]["prompt"]+stem).encode()).hexdigest()[:14]}.jpg').convert('RGBA')
    mask=Image.new('RGBA',base.size,(0,0,0,100));base=Image.alpha_composite(base,mask)
    choices=[f'A — {story["choice_a"]}',f'B — {story["choice_b"]}','What would YOU do? Comment A or B.']
    base=Image.alpha_composite(base,overlay('YOUR CHOICE?',badge,choices));base.convert('RGB').save(final)
    choiceclip=ASSETS/f'{stem}_choice.mp4';choice_dur=6
    run('ffmpeg','-y','-loglevel','error','-loop','1','-i',str(final),'-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-t',str(choice_dur),'-vf','fps=25,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','23','-c:a','aac','-shortest',str(choiceclip))
    clips.append(choiceclip)
    with tempfile.NamedTemporaryFile(mode='w',suffix='.txt',delete=False,encoding='utf-8') as f:
        for clip in clips:f.write("file '"+str(clip.resolve()).replace("'","'\\''")+"'\n")
        manifest=f.name
    try:run('ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',manifest,'-c','copy','-movflags','+faststart',str(target))
    finally:Path(manifest).unlink(missing_ok=True)
    actual=length(target)
    print(f'VIDEO: {target} | duration: {actual:.1f}s',flush=True)
    if not 45<=actual<=90: raise RuntimeError(f'Video rendered but duration {actual:.1f}s is outside 45-90 seconds. Adjust narration or timing before publishing.')
    (OUT/(stem+'_metadata.json')).write_text(json.dumps({'title':story['title'],'description':story['description'],'pinned_comment':story['pinned_comment'],'duration':actual},ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
