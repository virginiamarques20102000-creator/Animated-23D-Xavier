import torch,time,json,sys,os
from transformers import T5EncoderModel,AutoTokenizer
os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ltx');t=time.time();P=json.load(open('prompts.json'))
P={k:v for k,v in P.items() if not os.path.exists(f'i/{k}.pt')}
if P:
    m=T5EncoderModel.from_pretrained('m',gguf_file='t5-v1_1-xxl-encoder-Q5_K_M.gguf',dtype=torch.bfloat16).eval();k=AutoTokenizer.from_pretrained('m/cfg/tokenizer');print('carregou',time.time()-t,flush=True)
    with torch.inference_mode():
        for n,p in P.items():
            q=k(p,max_length=256,truncation=True,padding='max_length',return_tensors='pt');e=m(q.input_ids,attention_mask=q.attention_mask)[0];torch.save((e,q.attention_mask),f'i/{n}.pt');print(n,e.std().item(),round(time.time()-t),flush=True)
