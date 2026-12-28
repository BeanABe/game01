# Author: Vu Le Minh
# Speaks the shouts of the family with VOICEVOX and saves them as small MP3 files.
# Clips that already exist are kept; delete one to make it again.
# Usage: python tools/make_voices.py <folder with the VOICEVOX parts>
# Then run: npm run pack-voices
#   needs: pip install voicevox_core lameenc numpy, plus 0.vvm, 4.vvm, 9.vvm, 10.vvm, 15.vvm, the ONNX runtime
#   and the Open JTalk dictionary in that folder.
# Credit is required wherever these sounds are used: VOICEVOX:白上虎太郎 / VOICEVOX:小夜
#   / VOICEVOX:玄野武宏 / VOICEVOX:もち子(cv 明日葉よもぎ) / VOICEVOX:青山龍星 / VOICEVOX:四国めたん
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
DAD_HAPPY, DAD_ANGRY, MOM_HAPPY, MOM_ANGRY = 39, 40, 79, 78
SIR_HAPPY, SIR_ANGRY, MISS_HAPPY, MISS_ANGRY = 83, 81, 2, 6  # the teachers of the School Yard
ANGRY = (DAD_ANGRY, MOM_ANGRY, SIR_ANGRY, MISS_ANGRY)
LOUD = {'kid': 5200, 'parent': 7400, 'shout': 11500}  # how loud a line is on average, of 32768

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
    'hi': ('こんにちは！いっしょに、あそぼう！', HAPPY, 1.1),
    'cheer': ('がんばれー！', HAPPY, 1.15), 'dad': ('パパー、きてー！', HAPPY, 1.15), 'mom': ('ママー、きてー！', HAPPY, 1.15), 'teacher': ('せんせー、きてー！', HAPPY, 1.15),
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
    'hi': ('こんにちは！いっしょに、あそぼうね！', SAYO, 1.08),
    'cheer': ('おにいちゃん、がんばって！', SAYO, 1.15), 'dad': ('パパー、きてー！', SAYO, 1.1), 'mom': ('ママー、きてー！', SAYO, 1.1), 'teacher': ('せんせー、きてー！', SAYO, 1.1),
}
# The same lines, in English, are in src/config/text.ts (parentLines). Keep the order.
# shout: at the visitors, in anger. act: in the middle of the fight. kids: courage for Bean and Be.
DAD = {
    'shout1': ('こらあーっ！かいぶつども、でていけえーっ！', DAD_ANGRY, 1.12), 'shout2': ('うちの子に、手をだすなあーっ！', DAD_ANGRY, 1.1),
    'shout3': ('パパが、あいてだあ！かくごしろおーっ！', DAD_ANGRY, 1.12), 'shout4': ('おまえら！ぜったいに、ゆるさんぞおーっ！', DAD_ANGRY, 1.12),
    'act1': ('どけえーっ！', DAD_ANGRY, 1.1), 'act2': ('かえれえーっ！', DAD_ANGRY, 1.1), 'act3': ('まだ、やるかあーっ！', DAD_ANGRY, 1.12),
    'kids1': ('ふたりとも、よくやった！パパが、ついてるぞ！', DAD_HAPPY, 1.15), 'kids2': ('まけるな！おまえたちなら、できる！', DAD_HAPPY, 1.12),
    'kids3': ('こわくないぞ！いっしょに、たたかおう！', DAD_HAPPY, 1.12), 'bye': ('あとは、たのんだぞ！じしんを、もて！', DAD_HAPPY, 1.12),
}
MOM = {
    'shout1': ('こらあーっ！いたずらは、そこまでよおーっ！', MOM_ANGRY, 1.3), 'shout2': ('うちの子に、さわらないでえーっ！', MOM_ANGRY, 1.2),
    'shout3': ('ママを、おこらせたわねえーっ！', MOM_ANGRY, 1.15), 'shout4': ('いますぐ、おうちにかえりなさあーい！', MOM_ANGRY, 1.3),
    'act1': ('どきなさあーい！', MOM_ANGRY, 1.15), 'act2': ('ゆるしませえーん！', MOM_ANGRY, 1.15), 'act3': ('はんせいしなさあーい！', MOM_ANGRY, 1.25),
    'kids1': ('だいじょうぶ！ママが、ついてるからね！', MOM_HAPPY, 1.3), 'kids2': ('ふたりとも、すごいわ！そのちょうし！', MOM_HAPPY, 1.3),
    'kids3': ('あきらめないで！あなたたちなら、できる！', MOM_HAPPY, 1.35), 'bye': ('いつも、そばにいるからね！がんばって！', MOM_HAPPY, 1.25),
}

SIR = {
    'shout1': ('こらあーっ！ここは、がっこうだぞおーっ！', SIR_ANGRY, 1.15), 'shout2': ('うちの生徒に、手をだすなあーっ！', SIR_ANGRY, 1.15),
    'shout3': ('先生が、あいてだあーっ！', SIR_ANGRY, 1.12), 'shout4': ('ぜんいん、せいれーつ！', SIR_ANGRY, 1.1),
    'act1': ('どけえーっ！', SIR_ANGRY, 1.1), 'act2': ('しゅくだい、にばいだあーっ！', SIR_ANGRY, 1.15), 'act3': ('やりなおーし！', SIR_ANGRY, 1.12),
    'kids1': ('ふたりとも、よくがんばった！先生が、ついてるぞ！', SIR_HAPPY, 1.2), 'kids2': ('あきらめるな！きみたちなら、できる！', SIR_HAPPY, 1.18),
    'kids3': ('はなまるだ！そのちょうし！', SIR_HAPPY, 1.15), 'bye': ('あとは、まかせたぞ！また、あしたな！', SIR_HAPPY, 1.18),
}
MISS = {
    'shout1': ('こらあーっ！いたずらは、ゆるしませーん！', MISS_ANGRY, 1.15), 'shout2': ('生徒たちに、さわらないでえーっ！', MISS_ANGRY, 1.15),
    'shout3': ('先生、おこりますよおーっ！', MISS_ANGRY, 1.12), 'shout4': ('しずかに、しなさあーい！', MISS_ANGRY, 1.12),
    'act1': ('きりーつ！', MISS_ANGRY, 1.05), 'act2': ('わすれものですよおーっ！', MISS_ANGRY, 1.15), 'act3': ('はんせいしなさあーい！', MISS_ANGRY, 1.18),
    'kids1': ('だいじょうぶ！先生が、ついていますよ！', MISS_HAPPY, 1.15), 'kids2': ('ふたりとも、すごいですね！はなまるです！', MISS_HAPPY, 1.18),
    'kids3': ('あきらめないで！いっしょに、がんばりましょう！', MISS_HAPPY, 1.18), 'bye': ('とても、よくできました！おうえんしていますよ！', MISS_HAPPY, 1.18),
}


def angry(x: np.ndarray, rate: int) -> np.ndarray:
    """Turns a loud voice into a shout: less rumble, more of the sharp middle, and a throat pushed to its limit."""
    f = np.fft.rfftfreq(len(x), 1 / rate)
    lift = 1 + 1.1 * np.exp(-(np.log2(np.maximum(f, 1) / 2600) / 0.9) ** 2)
    x = np.fft.irfft(np.fft.rfft(x) * lift / (1 + (110 / np.maximum(f, 1)) ** 4), len(x))
    return np.tanh(x / (np.sqrt(np.mean(x ** 2)) * 1.9))


def main(parts: str) -> None:
    ort = Onnxruntime.load_once(filename=glob.glob(f'{parts}/ort/*/lib/voicevox_onnxruntime.dll')[0])
    synth = Synthesizer(ort, OpenJtalk(glob.glob(f'{parts}/dic/open_jtalk_dic*')[0]))
    for name in ('0.vvm', '4.vvm', '9.vvm', '10.vvm', '15.vvm'):
        with VoiceModelFile.open(f'{parts}/{name}') as model:
            synth.load_voice_model(model)
    out = Path('tools/voices')
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(kid, name, text, style, speed, pitch) for kid, lines, pitch in (('bean', BEAN, 0.02), ('be', BE, 0.05), ('dad', DAD, 0), ('mom', MOM, 0), ('sir', SIR, 0), ('miss', MISS, 0))
            for name, (text, style, speed) in lines.items()]
    for kid, name, text, style, speed, pitch in jobs:
        if (out / f'{kid}-{name}.mp3').exists():
            continue
        q = synth.create_audio_query(text, style)
        q.speed_scale, q.pitch_scale, q.intonation_scale = speed, pitch, 1.4
        shout = style in ANGRY
        if shout:
            q.pitch_scale, q.intonation_scale = 0.05, 1.7
            for phrase in q.accent_phrases:  # the end of every cry is drawn out
                if phrase.pause_mora or phrase is q.accent_phrases[-1]:
                    for mora in [m for m in phrase.moras if m.vowel not in ('cl', 'N')][-2:]:
                        mora.vowel_length *= 1.7
        q.pre_phoneme_length = q.post_phoneme_length = 0.02
        with wave.open(io.BytesIO(synth.synthesis(q, style))) as w:
            rate = w.getframerate()
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
        loud = np.sqrt(np.mean(x[np.abs(x) > 300] ** 2)) if np.any(np.abs(x) > 300) else 1  # same loudness for all lines
        if shout:
            x = angry(x, rate)
            loud = np.sqrt(np.mean(x[np.abs(x) > 0.02] ** 2))
        goal = LOUD['shout' if shout else 'parent' if kid not in ('bean', 'be') else 'kid']
        x = np.clip(x * goal / loud, -32000, 32000).astype(np.int16)
        enc = lameenc.Encoder()
        enc.set_bit_rate(56)
        enc.set_in_sample_rate(rate)
        enc.set_channels(1)
        enc.set_quality(2)
        (out / f'{kid}-{name}.mp3').write_bytes(enc.encode(x.tobytes()) + enc.flush())
        print(kid, name, f'{len(x) / rate:.2f}s peak {np.abs(x).max()}')
    names = {kid: list(lines) for kid, lines in (('bean', BEAN), ('be', BE), ('dad', DAD), ('mom', MOM), ('sir', SIR), ('miss', MISS))}
    assert names['bean'] == names['be'] and names['dad'] == names['mom'] == names['sir'] == names['miss']
    Path('src/audio/voiceList.ts').write_text(
        '// Author: Vu Le Minh\n// Written by tools/make_voices.py.\n'
        f'export const VOICES = {json.dumps(names["bean"])} as const;\n'
        f'export const PARENT_VOICES = {json.dumps(names["dad"])} as const;\n', encoding='utf-8', newline='\n')


main(sys.argv[1])
