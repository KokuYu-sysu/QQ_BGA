"""QQ | GPU background animation."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "PHQUASE,ZAQUVA - QQ.mp3"
OUT = ROOT / "output"
CACHE = OUT / "audio_features.npz"
BPM, OFFSET, FPS = 199.0, 0.6874, 60
BEAT = 60 / BPM
DURATION = 126.11
