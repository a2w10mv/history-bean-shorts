"""Word timings for captions, lip-sync, and shot timing.
python transcribe.py <story_folder> ["Name, Place, Odd Word"] [--lang en|tl|auto]
Reads <story>/voice.wav (any rate; converted to 16 kHz mono with ffmpeg), writes <story>/words.json
and prints every word with its start time so the shot list and story.py lip-sync can lock to the voice."""
import sys, os, json, subprocess, wave
import numpy as np
from faster_whisper import WhisperModel

args = sys.argv[1:]
lang = 'en'
if '--lang' in args:
    li = args.index('--lang')
    lang = args[li + 1]
    del args[li:li + 2]
P = args[0]
hint = args[1] if len(args) > 1 else ''

v16 = os.path.join(P, 'voice16.wav')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(P, 'voice.wav'), '-ac', '1', '-ar', '16000', v16], check=True)
r = wave.open(v16); a = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(np.float32)/32768
model_name = 'small.en' if lang == 'en' else 'small'
m = WhisperModel(model_name, device='cpu', compute_type='int8')
kw = dict(word_timestamps=True, initial_prompt=hint or None)
if lang not in ('auto', 'en'):
    kw['language'] = lang
seg, _ = m.transcribe(a, **kw)
W = [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for s in seg for w in s.words]
json.dump(W, open(os.path.join(P, 'words.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
end_t = W[-1]['e'] if W else 0.0
print(f'{len(W)} words, voice ends at {end_t:.2f} s -> NF = {int(round((end_t+1.0)*30))} frames')
print(' '.join(f"{w['w']}[{w['s']}]" for w in W))
