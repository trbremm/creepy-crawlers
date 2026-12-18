"""Ask the local hive to challenge a saved pupil without writing its answers."""
import argparse
import json
from pathlib import Path
from .escher_requests import HOME, read
from .escher_school import dump
from .vocabulary import locate
from . import hive

ROLE = """You run the language test lab for a drawing pupil. Give a new, natural
English phrasing of the supplied request with exactly the same visual meaning.
Preserve which marks belong to which parts. Change the wording substantially.
Return only the new request, no commentary."""
PROMPT = 'Draw a bird with ring eyes and star wings.'


def run(folder, replay):
    if replay:
        text = json.loads(replay.read_bytes())['challenge']
    else:
        locate()
        text = hive.consult(ROLE,PROMPT,60)
    if len(text)>400 or not text.isascii():
        raise ValueError('Inspect unsupported text')
    print(text,flush=True)
    records = []
    for i in range(3):
        model = json.loads((folder/f'pilot-{i}.json').read_bytes())
        original, challenge = read(model,[PROMPT,text])
        records.append(dict(index=i,original=original,challenge=challenge,
                            unchanged=bool(original) and challenge==original))
    dump(folder/'probe.json',dict(role=ROLE,prompt=PROMPT,challenge=text,results=records))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=HOME/'learning/hive')
    parser.add_argument('--replay',type=Path)
    args = parser.parse_args()
    run(args.folder,args.replay)
