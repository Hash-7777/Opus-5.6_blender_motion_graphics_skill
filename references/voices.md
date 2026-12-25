# Voices

How a stranger's agent gives a film a voice in an evening: a made-up narrator, or the person's own voice, copied from twenty seconds of reading.

**The short way to the person's own voice**

```
python3 scripts/voice_bank.py read                     shows the passage; they read it once, the way the film should sound
python3 scripts/voice_bank.py record me                records it (in their own terminal window), or use any recording they have
python3 scripts/voice_bank.py add me voices/me/take.wav --own
```

Then `"ref": "me"` in the film's `voice/voice.json`, and `python3 scripts/voice_words.py voice/voice.json landscape voice/raw` speaks every line in it, listens to each one and times every word. The recording and the copy stay in `voices/`, which is never committed and never uploaded.

How a film gets a voice people believe. The tools are `scripts/voice_bank.py` (whose voice) and `scripts/voice_words.py` (what it says, and when).

## Which voice

| Engine | Best at | Watch for |
|---|---|---|
| `ming` | acting: breaths, sighs, small laughs written into the line; a few built-in English voices that stay the same person from line to line | figures and units must be written as words; no Arabic |
| `voxcpm` | the closest copy of a voice, the clearest sound, thirty languages with Arabic among them; new people made from a description | needs a voice from the bank, or every line is a different person |
| `kokoro` | speed, on any computer | one reading a line, no acting, heard in many films already |

`ming` has a few speakers of its own; name one in `voice.json` (`"voice": "..."`) when the film needs a born speaker of an accent and nobody's voice is to be copied. Speak the same two lines with each and let the person choose.

Each film gets its own narrator, as it gets its own place and score. Describe a person, not a style: age, temper, what they think of the thing they are talking about. *A woman of about forty, low and warm, amused, unhurried* is a person. *Professional female voice* is not.

```
python3 scripts/voice_bank.py design host "a woman of about forty, low and warm, amused, unhurried"
```

Make three, play the person the same two lines from each, and let them choose by ear. Say plainly that you cannot hear. Then `voice_bank.py choose host voice.json` keeps the engine and settings of the read they picked, and a later film needs only `"ref": "host"`.

## Copying a real voice

Only the person's own voice, or someone's who said yes in their own words to this use. `voice_bank.py` keeps who, what they said, for which film and when, and the narration script refuses a voice without that record or agreed for something else. Never a public figure, a colleague "who won't mind", or a voice cut from a video. If a voice was made or copied, the description or end card says the narration is synthetic.

```
python3 scripts/voice_bank.py record me
python3 scripts/voice_bank.py add me voices/me/take.wav --own
```

- The copy takes the mood, the pace and the room of the clip. Record it the way the film should sound, standing, with a coat or a curtain near, a hand's width from the microphone.
- 10 to 25 seconds. More does not help; noise and echo hurt most.
- `add` measures the clip and says what would make it better. Record again rather than repair.

## Writing for a voice

- Whole sentences a person would say to a friend, contractions and all. Read the line aloud; if you would not say it, rewrite it.
- Vary the length. A long sentence, then three words.
- One thought to a line, read `"whole": true`: a person tells it in one breath, and the machine should too.
- **Ask which English before the first draft** (American or British), and keep the words, the spelling and the numbers in it. A copy of a voice keeps the accent of the person: when the film needs another accent, use a born speaker of it from the bank or a built-in voice, and do not try to steer the copy there.
- **Never ask a person to read a whole script.** One reading of half a minute is enough to copy a voice, and most people will not do more.
- Short words that sound like others ("me one, four real") come out as others. If the listening check hears something else, change the words, not the seed.
- One small sound every few lines at most ([Breathing] before a turn, one [Laughter] in a film). More is a tell.
- Punctuation is direction: a comma is a breath, a full stop is a landing, a question lifts.
- A figure that will still move before the film is out is said round ("more than twelve hundred") and shown exact: the picture can be counted again on the last day, the voice need not be spoken again.
- Figures, versions and product names as they are said ("one point seven"); respell a name in `say_as` and check it.

## Setting it up

Once, with the person's yes to the size. Everything runs on their own computer; after the download no connection is needed.

| Computer | Engine | Size | Gives |
|---|---|---|---|
| Mac with an Apple chip | `voxcpm` and `ming` | about 6 GB | cloning, new voices from a description, acting |
| any computer | `chatterbox` | about 5 GB | cloning; slow without a graphics card, still fine for a short film |
| any computer | `kokoro` | about 0.4 GB | a quick, clean narrator from a fixed list; no cloning |

Pick a folder outside the project and name it in the variable the scripts read.

**Apple chip** (`FILM_VOICES_DIR`)

```
cd "$FILM_VOICES_DIR" && uv venv --python 3.13 venv && uv pip install --python venv/bin/python "mlx-audio>=0.6.1"
HF_HOME="$PWD/hf" HF_HUB_DISABLE_XET=1 venv/bin/hf download mlx-community/VoxCPM2-4bit
HF_HOME="$PWD/hf" HF_HUB_DISABLE_XET=1 venv/bin/hf download mlx-community/Ming-3.0-tts-0.5B-bf16
```

Earlier versions of the package load the second model and say the wrong words.

**Any computer, with cloning** (`CHATTERBOX_DIR`)

```
cd "$CHATTERBOX_DIR" && uv venv --python 3.11 venv && uv pip install --python venv/bin/python chatterbox-tts "setuptools<81"
```

The model comes down with the first line it speaks. `"engine": "chatterbox"` and `"ref": "<name in the bank>"` in `voice.json`.

**Any computer, quick** (`KOKORO_DIR`): a `.venv` with `kokoro-onnx` in it, and the two files its page names, `kokoro-v1.0.onnx` and `voices-v1.0.bin`.

The licenses at the time of writing: VoxCPM2 and Kokoro Apache 2.0, Ming and Chatterbox MIT. Look again before a commercial film, and credit the engine in the description.

## Checking a read

The script listens to every clip with the computer's own speech recognition, gives each word the time it is really said at, and names a line whose words came out wrong. A name of the product's own is often heard as something close: judge that one by ear. Then read the list below against the clip or its picture.

- A stall, a hum or a swallowed last word: another `seed`.
- Every sentence falls the same way: rewrite one as a question or join two.
- Too even: use `ming` with a breath, or a clip with more life in it.

**One line sounds like a robot, and every setting is the same.** It happens to a line read by itself, away from the others, most often after a late change of words. It is measurable: its melody moves half as much as the film's and it sits lower. Do not argue with the settings; read it many times and choose.

```
"landscape": {"end@11": "the line", "end@12": "the line", ...}        in a file of its own; the number is the reading's seed
python3 scripts/voice_words.py readings.json landscape voice/try
python3 scripts/voice_tone.py voice.json landscape voice/raw           which lines of the film stand apart (FLAT)
python3 scripts/voice_tone.py voice.json landscape voice/raw voice/try the readings, nearest to the film first
```

- **Two sentences that belong together are read together**, in one breath, and cut at the pause between them. Of twenty-two readings of single sentences a third were flat; of twelve in one breath none was.
- Among the nearest, take one that ends falling when the thought ends, and rising only when something follows.
- Look at the whole film with `voice_tone.py` before the mix, not only at the line somebody named: the line after it was a little flat as well.
- A new reading has new moments: place the pictures again by its words (`cut.py`), and find names from the sound.

The acting engines need about 4 to 5 GB of free memory. Never run one beside a render.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
