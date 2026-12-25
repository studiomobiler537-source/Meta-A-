"""Local ComfyUI adapter. No cloud generation API is used."""
from __future__ import annotations
import json, os, time, urllib.request, urllib.parse
from pathlib import Path
from typing import Callable
from ..config import OUTPUT_DIR

class ComfyUIProvider:
    """Runs a user-supplied ComfyUI API workflow on this computer."""
    def __init__(self):
        self.base=os.getenv("FRAME_COMFY_URL","http://127.0.0.1:8188").rstrip("/")
        self.workflow_path=Path(os.getenv("FRAME_COMFY_WORKFLOW","video_engine/workflows/video_api.json"))
        self.prompt_node=os.getenv("FRAME_COMFY_PROMPT_NODE","")
        self.prompt_input=os.getenv("FRAME_COMFY_PROMPT_INPUT","text")
        self.negative_node=os.getenv("FRAME_COMFY_NEGATIVE_NODE","")
        self.negative_input=os.getenv("FRAME_COMFY_NEGATIVE_INPUT","text")
        self.timeout=max(60,int(os.getenv("FRAME_COMFY_TIMEOUT","7200")))

    def _request(self,path,payload=None):
        data=None if payload is None else json.dumps(payload).encode()
        req=urllib.request.Request(self.base+path,data=data,headers={"Content-Type":"application/json"} if data else {})
        with urllib.request.urlopen(req,timeout=60) as response:
            return response.read()

    def generate(self,job:dict,progress_callback:Callable):
        if not self.workflow_path.is_file():
            raise RuntimeError("Workflow ComfyUI ausente. Exporte um workflow em formato API e configure FRAME_COMFY_WORKFLOW.")
        if not self.prompt_node:
            raise RuntimeError("Configure FRAME_COMFY_PROMPT_NODE e FRAME_COMFY_PROMPT_INPUT no .env.")
        workflow=json.loads(self.workflow_path.read_text(encoding="utf-8"))
        if self.prompt_node not in workflow:
            raise RuntimeError("O nó de prompt configurado não existe no workflow.")
        workflow[self.prompt_node].setdefault("inputs",{})[self.prompt_input]=job["prompt"]
        if self.negative_node:
            if self.negative_node not in workflow:
                raise RuntimeError("O nó de prompt negativo configurado não existe.")
            workflow[self.negative_node].setdefault("inputs",{})[self.negative_input]=os.getenv("FRAME_COMFY_NEGATIVE_PROMPT","")
        result=json.loads(self._request("/prompt",{"prompt":workflow,"client_id":"frame-studio-local"}))
        prompt_id=result.get("prompt_id")
        if not prompt_id:
            raise RuntimeError("ComfyUI não retornou prompt_id.")
        deadline=time.time()+self.timeout
        progress_callback(5,"Modelo local","Tarefa enviada ao ComfyUI.")
        while time.time()<deadline:
            time.sleep(3)
            history=json.loads(self._request("/history/"+prompt_id))
            item=history.get(prompt_id)
            if not item:
                continue
            status=item.get("status",{})
            if status.get("status_str")=="error":
                raise RuntimeError("ComfyUI informou falha ao executar o workflow.")
            for node in item.get("outputs",{}).values():
                for kind in ("videos","gifs"):
                    for file in node.get(kind,[]):
                        filename=file.get("filename","")
                        if Path(filename).suffix.lower()!=".mp4":
                            continue
                        query=urllib.parse.urlencode({k:file[k] for k in ("filename","subfolder","type") if k in file})
                        raw=self._request("/view?"+query)
                        target=OUTPUT_DIR/(job["job_id"]+".mp4")
                        target.write_bytes(raw)
                        progress_callback(95,"Validando vídeo","MP4 recebido do modelo local.")
                        return str(target)
            if status.get("status_str")=="success" or status.get("completed"):
                raise RuntimeError("Workflow terminou sem MP4. Configure um nó de saída de vídeo MP4.")
            progress_callback(45,"Gerando cena","O modelo local ainda está processando.")
        raise TimeoutError("Tempo limite aguardando o ComfyUI.")
