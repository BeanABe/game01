# Author: Vu Le Minh
# Speaks the shouts of the family with VOICEVOX and saves them as small MP3 files.
# Clips that already exist are kept; delete one to make it again.
# Usage: python tools/make_voices.py <folder with the VOICEVOX parts>
# Then run: npm run pack-voices
#   needs: pip install voicevox_core lameenc numpy, plus 4.vvm, 9.vvm, 10.vvm, 15.vvm, the ONNX runtime
#   and the Open JTalk dictionary in that folder.
# Credit is required wherever these sounds are used: VOICEVOX:白上虎太郎 / VOICEVOX:小夜
#   / VOICEVOX:玄野武宏 / VOICEVOX:もち子(cv 明日葉よもぎ)
import glob
import io
import json
import sys
import wave
from pathlib import Path

import lameenc
import numpy as np
from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile

HAPPY, PLAIN, SCARED, CROSS, SAYO = 32, 12, 33, 34, 46
DAD_HAPPY, DAD_PLAIN, MOM_HAPPY, MOM_PLAIN = 39, 11, 79, 20

# name: (text, style, speed)
BEAN = {
    'start': ('よーし、いくぞー！', HAPPY, 1.1),
    'attack1': ('それっ！', HAPPY, 1.25), 'attack2': ('えいっ！', CROSS, 1.25), 'attack3': ('くらえー！', CROSS, 1.2),
    'pop1': ('やったー！', HAPPY, 1.15), 'pop2': ('あたったー！', HAPPY, 1.2),
    'bump': ('いてっ！', SCARED, 1.2), 'rest': ('ちょっと、きゅうけい。', SCARED, 1.1), 'rise': ('ふっかーつ！', HAPPY, 1.1),
    'milk': ('はい、ぎゅうにゅう！', HAPPY, 1.15), 'boss': ('うわあ、でっかーい！', SCARED, 1.1),
    'weapon': ('あたらしいぶきだ！', HAPPY, 1.2), 'fence': ('さくが、あぶない！', SCARED, 1.2),
    'special': ('みずふうせん、いっけー！', CROSS, 1.15), 'team': ('いっしょにいくよ！せーの！', HAPPY, 1.15),
    'clear': ('やったね！', HAPPY, 1.1), 'win': ('だいしょうりー！', HAPPY, 1.05), 'coins': ('おかねだー！', HAPPY, 1.15),
    'cheer': ('がんばれー！', HAPPY, 1.15), 'dad': ('パパー、きてー！', HAPPY, 1.15), 'mom': ('ママー、きてー！', HAPPY, 1.15),
}
BE = {
    'start': ('いくよー！', SAYO, 1.05),
    'attack1': ('えいっ！', SAYO, 1.2), 'attack2': ('やあっ！', SAYO, 1.2), 'attack3': ('えーい！', SAYO, 1.15),
    'pop1': ('やったあ！', SAYO, 1.1), 'pop2': ('あたったよ！', SAYO, 1.15),
    'bump': ('いたっ！', SAYO, 1.15), 'rest': ('ちょっと、おやすみ。', SAYO, 1.05), 'rise': ('もう、だいじょうぶ！', SAYO, 1.1),
    'milk': ('ぎゅうにゅう、どうぞ！', SAYO, 1.1), 'boss': ('わあ、おおきい！', SAYO, 1.1),
    'weapon': ('わあ、あたらしいの！', SAYO, 1.1), 'fence': ('さくが、こわれちゃう！', SAYO, 1.15),
    'special': ('あわあわ、ふわふわー！', SAYO, 1.05), 'team': ('おにいちゃん、いっしょに！せーの！', SAYO, 1.15),
    'clear': ('やったね！', SAYO, 1.05), 'win': ('わーい、かったよー！', SAYO, 1.05), 'coins': ('おかねが、いっぱーい！', SAYO, 1.1),
    'cheer': ('おにいちゃん、がんばって！', SAYO, 1.15), 'dad': ('パパー、きてー！', SAYO, 1.1), 'mom': ('ママー、きてー！', SAYO, 1.1),
}
# The same lines, in English, are in src/config/text.ts (parentLines). Keep the order.
DAD = {
    'hello1': ('しんぱいするな。パパが、きたぞ！', DAD_HAPPY, 1.15), 'hello2': ('おい、かいぶつ！かくごしろ！', DAD_PLAIN, 1.15),
    'hello3': ('パパに、まかせとけ！', DAD_HAPPY, 1.15), 'hello4': ('うちの子を、いじめるな！', DAD_PLAIN, 1.15),
    'hello5': ('ふたりとも、よくがんばったな！', DAD_HAPPY, 1.15), 'hello6': ('いっしょに、まもるぞ！', DAD_HAPPY, 1.15),
    'bye': ('あとは、たのんだぞ！', DAD_HAPPY, 1.15),
}
MOM = {
    'hello1': ('だいじょうぶ。ママが、きたよ！', MOM_HAPPY, 1.15), 'hello2': ('かいぶつさん！いたずらは、ゆるしません！', MOM_PLAIN, 1.2),
    'hello3': ('ママに、まかせて！', MOM_HAPPY, 1.1), 'hello4': ('うちの子に、さわらないで！', MOM_PLAIN, 1.2),
    'hello5': ('ふたりとも、えらいね！', MOM_HAPPY, 1.1), 'hello6': ('みんなで、がんばろう！', MOM_HAPPY, 1.1),
    'bye': ('いつも、そばに、いるからね！', MOM_HAPPY, 1.1),
}


def main(parts: str) -> None:
    ort = Onnxruntime.load_once(filename=glob.glob(f'{parts}/ort/*/lib/voicevox_onnxruntime.dll')[0])
    synth = Synthesizer(ort, OpenJtalk(glob.glob(f'{parts}/dic/open_jtalk_dic*')[0]))
    for name in ('4.vvm', '9.vvm', '10.vvm', '15.vvm'):
        with VoiceModelFile.open(f'{parts}/{name}') as model:
            synth.load_voice_model(model)
    out = Path('tools/voices')
    out.mkdir(parents=True, exist_ok=True)
    for kid, lines, pitch in (('bean', BEAN, 0.02), ('be', BE, 0.05), ('dad', DAD, 0), ('mom', MOM, 0)):
        for name, (text, style, speed) in lines.items():
            if (out / f'{kid}-{name}.mp3').exists():
                continue
            q = synth.create_audio_query(text, style)
            q.speed_scale, q.pitch_scale, q.intonation_scale = speed, pitch, 1.4
            q.pre_phoneme_length = q.post_phoneme_length = 0.02
            with wave.open(io.BytesIO(synth.synthesis(q, style))) as w:
                rate = w.getframerate()
                x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
            loud = np.sqrt(np.mean(x[np.abs(x) > 300] ** 2)) if np.any(np.abs(x) > 300) else 1  # same loudness for all lines
            x = np.clip(x * 5200 / loud, -32000, 32000).astype(np.int16)
            enc = lameenc.Encoder()
            enc.set_bit_rate(56)
            enc.set_in_sample_rate(rate)
            enc.set_channels(1)
            enc.set_quality(2)
            (out / f'{kid}-{name}.mp3').write_bytes(enc.encode(x.tobytes()) + enc.flush())
            print(kid, name, f'{len(x) / rate:.2f}s peak {np.abs(x).max()}')
    names = {kid: list(lines) for kid, lines in (('bean', BEAN), ('be', BE), ('dad', DAD), ('mom', MOM))}
    assert names['bean'] == names['be'] and names['dad'] == names['mom']
    Path('src/audio/voiceList.ts').write_text(
        '// Author: Vu Le Minh\n// Written by tools/make_voices.py.\n'
        f'export const VOICES = {json.dumps(names["bean"])} as const;\n'
        f'export const PARENT_VOICES = {json.dumps(names["dad"])} as const;\n', encoding='utf-8', newline='\n')


main(sys.argv[1])
