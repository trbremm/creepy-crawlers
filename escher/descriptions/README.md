# Read a definition before choosing a picture

Try a word and a description offline from the repository root.

```powershell
python -B -S -m pandora descriptions --read puppy
python -B -S -m pandora descriptions --read calf
python -B -S -m pandora descriptions --search "a long neck and spots"
python -B -S -m pandora descriptions --study
```

The first command finds a WordNet sense and the phrase that relates a
puppy to a dog. The second keeps conflicting possibilities open. The
third returns up to five candidates with character offsets in the query
and in the source. These are suggestions. Several animals share a long
neck. Search alone cannot start teaching.

## Follow the meaning to Escher

```powershell
python -B -m pandora animal-school puppy-study --description "Draw a puppy."
python -B -m pandora animal-school puppy-live --request "Draw a puppy."
```

Use fresh folders and the [school prerequisites](../dog/README.md).
The first command uses only the dictionary. The second asks the local
hive first. When the hive abstains, Pandora checks for an explicit
young animal relationship in every animal sense. An agreed catalog
proxy can supply a lesson. Look in intake.json for the unresolved
model replies and the text evidence. These records belong to the run.
No user history is needed. A matching adult reference preserves species
only. A duckling resolves to duck, which the current visual catalog lacks.

![The dog proxy, with no age change](../dog/selected.png)

## Where the English came from

[WordNet 3.0](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip)
from Princeton University, distributed in the NLTK corpus archive.
[License and notices](LICENSE) accompany the data. Keep them together.
The archive hash matches the Genesis extractor at 5f4d5663. To verify
the build, pass the downloaded ZIP to
`python -B -S -m pandora descriptions --archive PATH_TO_ZIP`.
It re-extracts every animal noun entry and compares the records and
license. No download occurs during a run.

Each animals.json row holds the sense offset, lowercased names with
spaces, and original definition. Hierarchy pointers are excluded.
The reader derives relationships from the sentences at load or request
time. The supplied English rule recognizes only a short young-animal
pattern. The animal domain excludes other meanings of words such as
kid. It cannot resolve unrestricted conversation.

The search index uses common word removal, simple plural stripping,
inverse document frequency, a length adjustment and adjacent word pairs.
It has no grammatical parser. Inspect [the evidence](study.json) and
[the experiment log](../../log/2026-12-18/1047-descriptions.md) for
failures, control results and the distinction between finding a word
and being able to draw it.
