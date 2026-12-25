# Copyright (c) 2026 Seif Hashish. MIT License.
"""The clock of the film. Run it again after every change: everything after the change moves by itself.

With a voice (voice/voice.json, spoken by scripts/voice_words.py) a shot is as long as its line:
    c.shot('open', [('a1', .3)], lands=.3 + c.at('a1', 'friend'))        the word 'friend' is the moment 'lands'
Without one, give the length yourself with least=. Every other name is a moment, in seconds from the shot's start.
"""
import os, sys
sys.path.insert(0, os.path.join(os.environ.get('SKILL', r'{{SKILL}}'), 'scripts'))
from film_clock import Clock

c = Clock(beat=.5, size='1920x1080')                   # cuts fall on this grid: half a second is a beat at 120 to the minute; 1080x1920 for a phone
c.shot('open', least=3, drop=.0, strike=.20)           # something is already falling when the film begins
c.shot('turn', least=3, light=.8)
c.shot('end', least=3.5, words=.4)
c.save()
