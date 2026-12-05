import hashlib
import json
import os
import re
import threading
from pathlib import Path
import numpy as np


def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True).encode()).hexdigest()


def save_json(path, value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    tmp.replace(path)


class CachedLLM:
    def __init__(self, config, cache, key):
        self.config=config;self.cache=Path(cache);self.key=key
        self.limit=threading.BoundedSemaphore(2);self.lock=threading.Lock()
        self.failures=[];self.usage=[];self.response_models=set()
        self.base_url=os.environ.get('OPENAI_BASE_URL') or 'https://api.openai.com/v1'
        from urllib.parse import urlsplit
        url=urlsplit(self.base_url)
        if url.username or url.password or url.query or url.fragment or url.scheme!='https':
            raise ValueError('OPENAI_BASE_URL deve ser HTTPS, sem credenciais/query na URL')

    async def __call__(self,prompt,system_prompt=None,history_messages=None,**kwargs):
        from openai import AsyncOpenAI
        messages=([{'role':'system','content':system_prompt}] if system_prompt else [])
        messages+=list(history_messages or [])+[{'role':'user','content':prompt}]
        options=dict(model=self.config['llm_model'],messages=messages,temperature=0.0,seed=self.config['seed'],max_tokens=kwargs.get('max_tokens',2048))
        identity=dict(options,base_url=self.base_url)
        path=self.cache/(digest(identity)+'.json')
        with self.limit:
            if path.exists():
                data=json.loads(path.read_text());cached=True
            else:
                try:
                    async with AsyncOpenAI(api_key=self.key,base_url=self.base_url,max_retries=0,timeout=90) as client:
                        response=await client.chat.completions.create(**options)
                    data={'identity':identity,'text':response.choices[0].message.content or '',
                          'response_model':response.model,'usage':response.usage.model_dump() if response.usage else {}}
                    with self.lock:save_json(path,data)
                    cached=False
                except Exception as error:
                    # Never expose SDK exception strings, which can include key fragments.
                    issue={'type':type(error).__name__,'status':getattr(error,'status_code',None),'cache_key':path.stem}
                    with self.lock:self.failures.append(issue)
                    raise RuntimeError(f"LLM falhou: tipo={issue['type']}, HTTP={issue['status']}; nenhuma repetição automática") from None
            with self.lock:
                self.usage.append({'cached':cached,'response_model':data['response_model'],**data['usage']})
                self.response_models.add(data['response_model'])
            return data['text']


class CachedEmbedding:
    def __init__(self,config,cache,fixture=False):
        self.config=config;self.cache=Path(cache);self.fixture=fixture;self.model=None
        self.cache_identity={'fixture':fixture,'model':config['embedding_model'],'revision':config['embedding_revision'],'task':'upstream_default'}
        self.backend_metadata={'kind':'engineering_fixture_hash_vectors' if fixture else 'jina-v3','revision':config['embedding_revision'],'task':'default; upstream instruction prefixes preserved'}

    def batch_encode(self,texts,instruction=None,norm=True):
        if isinstance(texts,str):texts=[texts]
        texts=[(instruction+' '+s) if instruction else s for s in texts]
        key=digest({'texts':texts,'norm':norm,'backend':self.cache_identity})
        path=self.cache/(key+'.npy')
        if path.exists():return np.load(path,allow_pickle=False)
        if self.fixture:
            arr=np.zeros((len(texts),64),dtype=np.float32)
            for i,text in enumerate(texts):
                for token in re.findall(r'\w+',text.lower()):arr[i,int(hashlib.sha256(token.encode()).hexdigest()[:8],16)%64]+=1
        else:
            if self.model is None:
                from sentence_transformers import SentenceTransformer
                self.model=SentenceTransformer(self.config['embedding_model'],revision=self.config['embedding_revision'],trust_remote_code=True)
                self.model.eval()
                import inspect
                auto=self.model[0].auto_model
                file=Path(inspect.getfile(type(auto)))
                self.backend_metadata['remote_code_file']=str(file)
                self.backend_metadata['remote_code_sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
                # Metadata is logged; it must not change the identity of previously cached inputs.
            arr=self.model.encode(texts,batch_size=self.config['embedding_batch_size'],convert_to_numpy=True,show_progress_bar=False,normalize_embeddings=False)
        if norm:
            den=np.linalg.norm(arr,axis=1,keepdims=True);arr=arr/np.where(den==0,1,den)
        path.parent.mkdir(parents=True,exist_ok=True);np.save(path,arr,allow_pickle=False)
        return arr


class StoreView:
    def __init__(self,store,ids):self.store=store;self.ids=list(ids)
    def get_all_ids(self):return list(self.ids)
    def get_all_id_to_rows(self):return {k:self.store.get_row(k) for k in self.ids}
    def get_row(self,key):
        if key not in self.ids:raise KeyError(key)
        return self.store.get_row(key)
    def get_rows(self,keys,**kwargs):return {k:self.get_row(k) for k in keys}
    def get_embeddings(self,keys,**kwargs):
        if not set(keys)<=set(self.ids):raise KeyError('ID fora da visão elegível')
        return self.store.get_embeddings(keys,**kwargs)
