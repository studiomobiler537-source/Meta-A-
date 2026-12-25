"""Loopback-only API for FRAME STUDIO."""
from __future__ import annotations
import os,uuid,secrets,json,time,urllib.request
from pathlib import Path
from fastapi import FastAPI,File,Form,HTTPException,UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
from video_engine.config import DATA_DIR,OUTPUT_DIR
from video_engine.engine import create_job as enqueue_job,get_job as read_job,list_jobs
from video_engine.hardware import inspect_hardware
app=FastAPI(title="FRAME STUDIO Local Video Engine API",version="1.0.0")
origins=[x.strip() for x in os.getenv("ALLOWED_ORIGINS","https://studiomobiler537-source.github.io,http://localhost:8000,http://127.0.0.1:8000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=False,allow_methods=["GET","POST"],allow_headers=["Content-Type","X-Frame-Token"])
@app.middleware("http")
async def require_local_token(request,call_next):
 if request.url.path.startswith("/api/jobs"):
  expected=os.getenv("FRAME_API_TOKEN","")
  supplied=request.headers.get("X-Frame-Token","")
  from fastapi.responses import JSONResponse
  if not expected:
   return JSONResponse(status_code=503,content={"detail":"Configure FRAME_API_TOKEN em video_engine/.env antes de usar a API."})
  if not secrets.compare_digest(supplied,expected):
   return JSONResponse(status_code=401,content={"detail":"Token local ausente ou inválido."})
 return await call_next(request)
class GenerateRequest(BaseModel):
 prompt:str=Field(min_length=10,max_length=20000)
 duration_seconds:int=Field(default=5,ge=3,le=60)
 aspect_ratio:str=Field(default="16:9",pattern=r"^(16:9|9:16|1:1)$")
 reference_images:list[str]=Field(default_factory=list,max_length=35)
@app.get("/api/health")
async def health(): return {"ok":True,"service":"FRAME STUDIO local API","engine":"local-worker","video_generation":"requires_local_model","message":"API ativa; confira o diagnóstico do motor."}
@app.get("/api/engine/health")
async def engine_health():
 hw=inspect_hardware(); jobs=list_jobs(100)
 heartbeat=DATA_DIR/"worker_heartbeat.json"; worker_online=False
 try: worker_online=(time.time()-heartbeat.stat().st_mtime)<20
 except OSError: pass
 model_ready=False
 if os.getenv("FRAME_VIDEO_PROVIDER","unconfigured")=="comfyui":
  workflow=Path(os.getenv("FRAME_COMFY_WORKFLOW","video_engine/workflows/video_api.json")).expanduser()
  if workflow.is_file() and os.getenv("FRAME_COMFY_PROMPT_NODE"):
   try:
    base=os.getenv("FRAME_COMFY_URL","http://127.0.0.1:8188").rstrip("/")
    with urllib.request.urlopen(base+"/system_stats",timeout=2): model_ready=True
   except Exception: pass
 return {"ok":True,"hardware":hw,"queue":{"queued":sum(j["status"]=="queued" for j in jobs),"running":sum(j["status"] in ("preparing","generating","assembling") for j in jobs),"completed":sum(j["status"]=="completed" for j in jobs),"failed":sum(j["status"]=="failed" for j in jobs)},"model_status":"comfyui_online_workflow_configured" if model_ready else "not_ready","worker_online":worker_online,"worker_note":"Worker ativo." if worker_online else "Worker não detectado; inicie a tarefa do motor."}
@app.post("/api/jobs")
async def create_job(body:GenerateRequest):
 refs=[]
 for i,data in enumerate(body.reference_images):
  if not data.startswith("data:image/"): raise HTTPException(400,"Referência de imagem inválida.")
  refs.append({"kind":"image_data","name":f"reference_{i+1}","data":data})
 job=enqueue_job(body.prompt,body.duration_seconds,body.aspect_ratio,refs)
 return {"job_id":job["job_id"],"status":job["status"],"progress":job["progress"],"message":job["message"]}
@app.post("/api/jobs/upload")
async def create_job_upload(prompt:str=Form(...,min_length=10,max_length=20000),duration_seconds:int=Form(5,ge=3,le=60),aspect_ratio:str=Form("16:9",pattern=r"^(16:9|9:16|1:1)$"),images:list[UploadFile]=File(default=[]),videos:list[UploadFile]=File(default=[])):
 if len(images)>35: raise HTTPException(413,"O limite é de 35 fotos.")
 if len(videos)>4: raise HTTPException(413,"O limite é de 4 vídeos.")
 jid=uuid.uuid4().hex; folder=DATA_DIR/"references"/jid; folder.mkdir(parents=True,exist_ok=True); refs=[]; total=0
 try:
  for kind,uploads in (("image",images),("video",videos)):
   for i,upload in enumerate(uploads):
    data=await upload.read(50*1024*1024+1)
    if len(data)>50*1024*1024: raise HTTPException(413,"Cada arquivo pode ter até 50 MB.")
    if not data: continue
    total+=len(data)
    if total>200*1024*1024: raise HTTPException(413,"Referências excedem 200 MB no total.")
    suffix=Path(upload.filename or "").suffix.lower()
    allowed={".jpg",".jpeg",".png",".webp"} if kind=="image" else {".mp4",".mov",".webm"}
    if suffix not in allowed: raise HTTPException(415,f"Formato de {kind} não permitido.")
    target=folder/f"{kind}_{i+1}{suffix}"; target.write_bytes(data)
    refs.append({"kind":kind,"name":upload.filename or target.name,"path":str(target.resolve()),"size":len(data)})
  job=enqueue_job(prompt,duration_seconds,aspect_ratio,refs)
  return {"job_id":job["job_id"],"status":job["status"],"progress":job["progress"],"message":job["message"]}
 except Exception:
  for p in folder.glob("*"): p.unlink(missing_ok=True)
  raise
@app.get("/api/jobs")
async def recent_jobs(): return {"jobs":list_jobs(50)}
@app.get("/api/jobs/{job_id}")
async def get_job(job_id:str):
 job=read_job(job_id)
 if not job: raise HTTPException(404,"Tarefa não encontrada.")
 safe={k:v for k,v in job.items() if k not in ("reference_images","reference_videos","references")}
 if job["status"]=="completed" and job.get("output_path"): safe["video_url"]=f"/api/jobs/{job_id}/video"
 return safe
@app.get("/api/jobs/{job_id}/video")
async def get_video(job_id:str):
 job=read_job(job_id)
 if not job or job["status"]!="completed" or not job.get("output_path"): raise HTTPException(404,"Vídeo ainda não disponível.")
 path=Path(job["output_path"]).resolve()
 try: path.relative_to(OUTPUT_DIR.resolve())
 except ValueError: raise HTTPException(403,"Caminho de saída inválido.")
 if not path.is_file(): raise HTTPException(404,"Arquivo MP4 não encontrado.")
 return FileResponse(path,media_type="video/mp4",filename=f"frame-studio-{job_id}.mp4")
