"""
HX CosyVoice3 - Advanced Text-to-Speech for ComfyUI
Zero-shot voice cloning, cross-lingual synthesis, and instruction-based control
"""

import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

# Import nodes
from .nodes.model_loader import HX_CosyVoice3_ModelLoader
from .nodes.zero_shot import HX_CosyVoice3_ZeroShot
from .nodes.cross_lingual import HX_CosyVoice3_CrossLingual
from .nodes.voice_conversion import HX_CosyVoice3_VoiceConversion
from .nodes.audio_crop import HX_CosyVoice3_AudioCrop
from .nodes.dialog import HX_CosyVoice3_Dialog
from .nodes.instruct2 import HX_CosyVoice3_Instruct2
from .nodes.save_speaker import HX_CosyVoice3_SaveSpeaker
from .nodes.speaker_clone import HX_CosyVoice3_SpeakerClone
from .nodes.speaker_instruct2 import HX_CosyVoice3_SpeakerInstruct2

# Node class mappings
NODE_CLASS_MAPPINGS = {
    "HX_CosyVoice3_ModelLoader": HX_CosyVoice3_ModelLoader,
    "HX_CosyVoice3_ZeroShot": HX_CosyVoice3_ZeroShot,
    "HX_CosyVoice3_CrossLingual": HX_CosyVoice3_CrossLingual,
    "HX_CosyVoice3_VoiceConversion": HX_CosyVoice3_VoiceConversion,
    "HX_CosyVoice3_AudioCrop": HX_CosyVoice3_AudioCrop,
    "HX_CosyVoice3_Dialog": HX_CosyVoice3_Dialog,
    "HX_CosyVoice3_Instruct2": HX_CosyVoice3_Instruct2,
    "HX_CosyVoice3_SaveSpeaker": HX_CosyVoice3_SaveSpeaker,
    "HX_CosyVoice3_SpeakerClone": HX_CosyVoice3_SpeakerClone,
    "HX_CosyVoice3_SpeakerInstruct2": HX_CosyVoice3_SpeakerInstruct2,
}

# Node display name mappings
NODE_DISPLAY_NAME_MAPPINGS = {
    "HX_CosyVoice3_ModelLoader": "HX CosyVoice3 Model Loader",
    "HX_CosyVoice3_ZeroShot": "HX CosyVoice3 Zero-Shot Clone",
    "HX_CosyVoice3_CrossLingual": "HX CosyVoice3 Cross-Lingual",
    "HX_CosyVoice3_VoiceConversion": "HX CosyVoice3 Voice Conversion",
    "HX_CosyVoice3_AudioCrop": "HX CosyVoice3 Audio Crop",
    "HX_CosyVoice3_Dialog": "HX CosyVoice3 Dialog",
    "HX_CosyVoice3_Instruct2": "HX CosyVoice3 Instruct2",
    "HX_CosyVoice3_SaveSpeaker": "HX CosyVoice3 Save Speaker",
    "HX_CosyVoice3_SpeakerClone": "HX CosyVoice3 Speaker Clone",
    "HX_CosyVoice3_SpeakerInstruct2": "HX CosyVoice3 Speaker Instruct2",
}

# ASCII art banner
ascii_art = """

"""
print(f"\033[35m{ascii_art}\033[0m")
print("HX CosyVoice3 Custom Nodes Loaded - Version 1.2.1")

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
