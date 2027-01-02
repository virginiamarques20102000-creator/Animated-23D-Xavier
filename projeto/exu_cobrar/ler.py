import sherpa_onnx,sys,glob,subprocess,numpy as np
D='p3/asr/m/sherpa-onnx-whisper-small/small-';r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',language='pt',task='transcribe',num_threads=2)
for f in sorted(sum([glob.glob(a) for a in sys.argv[1:]],[])):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32);s=r.create_stream();s.accept_waveform(16000,np.r_[np.zeros(3200,np.float32),x,np.zeros(8000,np.float32)]);r.decode_stream(s);print(f.split('/')[-1],s.result.text,flush=True)
