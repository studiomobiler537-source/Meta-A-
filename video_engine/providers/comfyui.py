"""ComfyUI adapter for a locally installed, user-configured video workflow."""
from __future__ import annotations
import json,os,time,uuid,urllib.parse,urllib.request
import websocket
from pathlib import Path
from typing import Callable
from ..config import OUTPUT_DIR
class ComfyUIProvider:
 def __init__(self):
  self.base=os.getenv("FRAME_COMFY_URL","http://127.0.0.1:8188").rstrip("/")
  self.workflow=Path(os.getenv("FRAME_COMFY_WORKFLOW","video_engine/workflows/video_api.json")).expanduser()
  self.prompt_node=os.getenv("FRAME_COMFY_PROMPT_NODE",""); self.prompt_input=os.getenv("FRAME_COMFY_PROMPT_INPUT","text")
  self.image_node=os.getenv("FRAME_COMFY_IMAGE_NODE",""); self.image_input=os.getenv("FRAME_COMFY_IMAGE_INPUT","image")
  self.video_node=os.getenv("FRAME_COMFY_VIDEO_NODE",""); self.video_input=os.getenv("FRAME_COMFY_VIDEO_INPUT","file")
  self.comfy_input=Path(os.getenv("FRAME_COMFY_INPUT_DIR","")).expanduser() if os.getenv("FRAME_COMFY_INPUT_DIR") else None
  self.timeout=max(60,int(os.getenv("FRAME_COMFY_TIMEOUT","7200")))
 def _request(self,path,data=None,content_type=None,timeout=60):
  headers={}
  if data is not None: headers["Content-Type"]=content_type or "application/json"
  req=urllib.request.Request(self.base+path,data=data,headers=headers)
  with urllib.request.urlopen(req,timeout=timeout) as response: return response.read()
 def _upload_image(self,path:Path)->str:
  boundary="----FrameStudio"+uuid.uuid4().hex
  body=(f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{path.name}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode()+path.read_bytes()+f'\r\n--{boundary}--\r\n'.encode()
  result=json.loads(self._request("/upload/image",body,f"multipart/form-data; boundary={boundary}"))
  if not result.get("name"): raise RuntimeError("ComfyUI não confirmou o upload da imagem.")
  return result["name"]
 def generate(self,job:dict,progress:Callable)->str:
  if not self.workflow.is_file(): raise RuntimeError("Workflow ComfyUI não encontrado. Exporte um workflow local em formato API.")
  if not self.prompt_node: raise RuntimeError("Configure FRAME_COMFY_PROMPT_NODE e FRAME_COMFY_PROMPT_INPUT no .env.")
  graph=json.loads(self.workflow.read_text(encoding="utf-8"))
  if self.prompt_node not in graph: raise RuntimeError(f"Nó de prompt {self.prompt_node} não existe.")
  graph[self.prompt_node].setdefault("inputs",{})[self.prompt_input]=job["prompt"]
  fps=max(1,int(os.getenv("FRAME_COMFY_FPS","16"))); frames=max(17,int(job.get("duration_seconds",5)*fps)+1)
  tokens={"{{duration_seconds}}":int(job.get("duration_seconds",5)),"{{frame_count}}":frames,"{{fps}}":fps,"{{width}}":int(os.getenv("FRAME_COMFY_WIDTH","832")),"{{height}}":int(os.getenv("FRAME_COMFY_HEIGHT","480"))}
  for node in graph.values():
   for key,value in list(node.get("inputs",{}).items()):
    if isinstance(value,str) and value in tokens: node["inputs"][key]=tokens[value]
  extra=os.getenv("FRAME_COMFY_INPUTS_JSON","")
  if extra:
   for node_id,values in json.loads(extra).items():
    if node_id not in graph: raise RuntimeError(f"Nó configurado não existe: {node_id}")
    graph[node_id].setdefault("inputs",{}).update(values)
  image_ref=next((Path(x["path"]) for x in job.get("reference_images",[]) if x.get("path") and Path(x["path"]).is_file()),None)
  if job.get("reference_images") and not self.image_node:
   raise RuntimeError("Há fotos anexadas, mas FRAME_COMFY_IMAGE_NODE não foi configurado para este workflow.")
  if self.image_node and image_ref:
   if self.image_node not in graph: raise RuntimeError("Nó de imagem configurado não existe.")
   graph[self.image_node].setdefault("inputs",{})[self.image_input]=self._upload_image(image_ref)
  video_ref=next((Path(x["path"]) for x in job.get("reference_videos",[]) if x.get("path") and Path(x["path"]).is_file()),None)
  if job.get("reference_videos") and not self.video_node:
   raise RuntimeError("Há vídeos anexados, mas FRAME_COMFY_VIDEO_NODE não foi configurado para este workflow.")
  if self.video_node and video_ref:
   if self.video_node not in graph: raise RuntimeError("Nó de vídeo configurado não existe.")
   if self.comfy_input is None or not self.comfy_input.is_dir():
    raise RuntimeError("Configure FRAME_COMFY_INPUT_DIR com a pasta input do ComfyUI para usar vídeo de referência.")
   import shutil
   copied=self.comfy_input/(job["job_id"]+video_ref.suffix.lower())
   shutil.copy2(video_ref,copied)
   graph[self.video_node].setdefault("inputs",{})[self.video_input]=copied.name
  client_id="frame-studio-"+uuid.uuid4().hex
  ws=None
  try:
   ws_url=self.base.replace("https://","wss://").replace("http://","ws://")+"/ws?clientId="+client_id
   ws=websocket.create_connection(ws_url,timeout=2,enable_multithread=True)
  except Exception:
   ws=None
  progress(3,"Enviando workflow","Enviando a tarefa para o modelo local.")
  response=json.loads(self._request("/prompt",json.dumps({"prompt":graph,"client_id":client_id}).encode()))
  prompt_id=response.get("prompt_id")
  if not prompt_id: raise RuntimeError("ComfyUI recusou o workflow: "+json.dumps(response.get("node_errors",response),ensure_ascii=False)[:1000])
  deadline=time.time()+self.timeout; stage="queued"
  try:
   while time.time()<deadline:
    if ws is not None:
     try:
      event=json.loads(ws.recv()); kind=event.get("type",""); data=event.get("data",{})
      if data.get("prompt_id") not in (None,prompt_id): continue
      if kind=="progress":
       maximum=max(1,int(data.get("max",1))); value=max(0,int(data.get("value",0)))
       progress(5+90*min(1,value/maximum),"Gerando vídeo",f"Progresso real do modelo: {value}/{maximum}.")
       stage="running"
      elif kind=="executing" and data.get("node") is None: stage="finished"
      elif kind=="execution_error": raise RuntimeError("ComfyUI informou erro durante a geração.")
     except websocket.WebSocketTimeoutException:
      pass
     except (ValueError,websocket.WebSocketConnectionClosedException):
      ws=None
    else:
     time.sleep(3)
    history=json.loads(self._request("/history/"+urllib.parse.quote(prompt_id)))
    item=history.get(prompt_id)
    if not item:
     if stage=="queued": progress(5,"Na fila","Aguardando o modelo local.")
     continue
    status=item.get("status",{})
    if status.get("status_str")=="error": raise RuntimeError("Workflow falhou no ComfyUI. Consulte o terminal do ComfyUI.")
    for node in item.get("outputs",{}).values():
     for key in ("videos","gifs"):
      for file in node.get(key,[]):
       if Path(file.get("filename","")).suffix.lower()!=".mp4": continue
       query=urllib.parse.urlencode({k:file[k] for k in ("filename","subfolder","type") if k in file})
       raw=self._request("/view?"+query,timeout=180)
       target=OUTPUT_DIR/(job["job_id"]+".mp4"); target.write_bytes(raw)
       if len(raw)<1024: raise RuntimeError("O arquivo MP4 recebido está incompleto.")
       progress(99,"Validando MP4","O vídeo foi recebido; validando o arquivo final.")
       return str(target)
    if status.get("status_str")=="success" or status.get("completed"): raise RuntimeError("Workflow terminou sem MP4. Configure um nó Save Video com saída MP4.")
   raise TimeoutError("Tempo limite de geração excedido; a tarefa não será marcada como concluída.")
  finally:
   if ws is not None: ws.close()
