"""python -m basis shelf.json [genome.json [inputs.json]]"""
import json
import sys
from pathlib import Path
from .language import grammar, compile_bit, run

def load(i):
    return json.loads(Path(sys.argv[i]).read_text(encoding="utf-8-sig"))

if __name__=="__main__":
    if not 2 <= len(sys.argv) <= 4:
        sys.exit(__doc__)
    try:
        shelf = load(1)
        result = grammar(shelf)
        if len(sys.argv)>2:
            ports,tree = load(2)
            result = compile_bit(tree,ports,shelf)
            if len(sys.argv)>3:
                result = list(run(result,load(3)))
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,TypeError,AttributeError) as e:
        sys.exit(f"Invalid circuit or input: {e}")
