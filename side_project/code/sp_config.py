"""Side project (microstates and dream reports): fixed settings from PLAN.md (version 1, locked 11 Dec 2026).

Folders
  RAW      downloaded Figshare zips, read-only (never changed)
  EXT      EDF files extracted from the zips, renamed to keys (set 9 file names hold initials)
  PRIVATE  key -> original file name, the DREAM index and the locked reports; never shared or committed
  WORK     cleaned awakenings, maps, fitted measures, results (aggregate tables only leave this folder)
"""
from pathlib import Path

ROOT = Path(r"C:\NeuroState_Fast\side_project")
RAW = ROOT / "raw"
EXT = ROOT / "extracted"
PRIVATE = ROOT / "private"
WORK = ROOT / "work"
CLEAN = WORK / "clean"
CODE = Path(__file__).parent

PY_EEG = r"G:\NeuroState\Claude_Workspace\venvs\eeg_report\Scripts\python.exe"  # has mne 1.13.2
OCTAVE = r"C:\NeuroState_Fast\tools\octave-11.3.0-w64\mingw64\bin\octave-cli.exe"
MSDIR = r"C:\NeuroState_Fast\tools\microstates"  # MICROSTATELAB commit 3e142e3
KOENIG = Path(r"G:\NeuroState\Claude_Workspace\epilepsy\templates\koenig2002_19ch.json")

SETS = ["1", "9", "13", "16", "17", "18"]
TEST_SETS = ["9", "16", "1", "17", "18"]
MAP_SET = "13"

# section 5
CH19 = ["FP1", "FP2", "F7", "F3", "FZ", "F4", "F8", "T3", "C3", "CZ", "C4", "T4", "T5", "P3", "PZ", "P4", "T6",
        "O1", "O2"]
RENAME = {"T7": "T3", "T8": "T4", "P7": "T5", "P8": "T6"}
REF_CHANNEL = {"1": "CZ", "13": "CZ"}  # Amendment 1: recording reference, kept at zero where constant
FRONTAL_EYE = ["FP1", "FP2", "F7", "F8"]  # dropped in the yardstick's eye-movement check (8.1)
POSTERIOR = ["O1", "O2", "P3", "P4", "T5", "T6"]  # report benchmark (8.2)
WIN_FROM_END, WIN_TO_END = 60.0, 5.0  # seconds before the end of the recording
L_FREQ, H_FREQ = 1.0, 30.0
SFREQ = 128
MAX_MISSING_CH = 2  # a set missing more drops out
FLAT_SD_UV, HIGH_SD_FACTOR = 0.5, 5.0
MAX_BAD_CH = 3  # more than this drops the awakening
AMP_UV = 300.0
HF_BAND, HF_ROBUST_SD = (20.0, 30.0), 5.0
MIN_RUN_S, MIN_CLEAN_S = 2.0, 30.0
SD_RANGE_UV = (3.0, 100.0)

# section 6
K = 5
KMEANS_RESTARTS = 100
GATE_R = 0.8

# section 7
N_PERM = 10000
SEED = 2026
ALPHA = 0.05
MARGIN = 0.4
DF_T = 30
MIN_PEOPLE = 30

STAGES_NREM = ("N2", "N3/NREM3/NREM4")
REPORTS = ("Experience", "No experience")
