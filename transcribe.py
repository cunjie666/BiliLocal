import sys, json, re
from pathlib import Path
BASE = Path(__file__).resolve().parent
DATA = BASE / "runtime"
sys.path.insert(0, str(DATA / 'ort'))
import numpy as np
import kaldi_native_fbank as knf
import onnxruntime as ort

def transcribe(path):
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(DATA/'para.onnx'), options, providers=['CPUExecutionProvider'])
    tokens = json.loads((DATA/'tokens.json').read_text('utf8'))
    offset, scale = [np.fromstring(line.split('[')[1].split(']')[0], sep=' ', dtype='float32')
                     for line in (DATA/'am.mvn').read_text().splitlines() if 'LearnRateCoef' in line]
    opts = knf.FbankOptions()
    opts.frame_opts.dither = 0
    opts.frame_opts.window_type = 'hamming'
    opts.mel_opts.num_bins = 80
    samples = np.memmap(path, dtype='<i2', mode='r')
    start = 0
    while start < len(samples)-800:
        end = min(len(samples), start+25*16000)
        if end < len(samples):
            region = samples[end-5*16000:end].astype('float32').reshape(-1,1600)
            end -= (len(region)-np.argmin(np.mean(region**2,axis=1)))*1600-800
        bank = knf.OnlineFbank(opts)
        bank.accept_waveform(16000, samples[start:end].astype('float32').tolist())
        mel = np.stack([bank.get_frame(i) for i in range(bank.num_frames_ready)])
        joined = np.pad(mel, ((3,3),(0,0)), mode='edge')
        frames = np.lib.stride_tricks.sliding_window_view(joined,(7,80))[::6].reshape(-1,560)
        feats = ((frames+offset)*scale)[None]
        scores, lengths = session.run(None, {'speech':feats, 'speech_lengths':np.array([len(frames)],np.int32)})[:2]
        ids = scores[0,:int(lengths.flatten()[0])].argmax(-1)
        text = ''.join(tokens[i] for i in ids if i>2).replace('@@','')
        if len(text)>12:
            text = re.sub(r'(.{1,8})\1{5,}',r'\1',text)
        yield int(start/16000), text, end/len(samples)
        start = end
if __name__ == '__main__':
    with open(sys.argv[2],'w',encoding='utf8') as out:
        for t,text,_ in transcribe(sys.argv[1]):
            print(t,text,file=out,flush=True)
