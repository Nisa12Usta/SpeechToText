from pathlib import Path
import os
from openai import OpenAI
import scipy.io.wavfile as wav
import sounddevice as sd


 
def sesi_kaydet(output_path:str,duration_sec:int=5) -> Path:
    audio = sd.rec(
        int(duration_sec * 16000),
            samplerate=16000,
            channels=1,
            dtype="int16",
            )
    
    sd.wait()#kayıt bitene kadar bekle
    print("kayıt tamamlandı")
    path = Path(output_path)
    wav.write(path,16000,audio)
    return path
#sesi_kaydet(output_path="C:/Users/nisan/OneDrive/Desktop/LPYZE/SpeechToText/muzik.wav")

def transkript_ses(audio_path:Path) -> str:
    api_key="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"
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY gir fakir"

        )
    client = OpenAI(api_key=api_key)
    with open(audio_path,"rb") as audio:
        transkript = client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=audio,
            language="tr"
        )
        return transkript.text.strip()

transkript=transkript_ses("./muzik.wav")


