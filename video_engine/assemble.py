"""Normalize and join generated scene clips with local FFmpeg."""
from __future__ import annotations
import argparse,json,shutil,subprocess
from pathlib import Path

def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def assemble(manifest_path,output_path,fps=24,width=1280,height=720):
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg não encontrado no PATH.")
    manifest=json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    clips=manifest.get("clips",[])
    if not clips:
        raise ValueError("Manifesto precisa conter ao menos um clipe.")
    work=Path(output_path).resolve().parent/".frame_assembly"
    work.mkdir(parents=True,exist_ok=True)
    normalized=[]
    for index,entry in enumerate(clips):
        source=Path(entry["path"]).resolve()
        if not source.is_file():
            raise FileNotFoundError(source)
        target=work/f"scene_{index:03d}.mp4"
        vf=f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={fps},format=yuv420p"
        run([ffmpeg,"-y","-i",str(source),"-vf",vf,"-an","-c:v","libx264","-preset","medium","-crf","20","-movflags","+faststart",str(target)])
        normalized.append(target)
    cmd=[ffmpeg,"-y"]
    for clip in normalized:
        cmd += ["-i",str(clip)]
    inputs="".join(f"[{i}:v:0]" for i in range(len(normalized)))
    cmd += ["-filter_complex",f"{inputs}concat=n={len(normalized)}:v=1:a=0[outv]","-map","[outv]"]
    audio=manifest.get("audio")
    if audio:
        audio_path=Path(audio).resolve()
        if not audio_path.is_file():
            raise FileNotFoundError(audio_path)
        cmd += ["-i",str(audio_path),"-map",f"{len(normalized)}:a:0","-c:a","aac","-shortest"]
    else:
        cmd += ["-an"]
    destination=Path(output_path).resolve()
    destination.parent.mkdir(parents=True,exist_ok=True)
    cmd += ["-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(destination)]
    run(cmd)
    if not destination.is_file() or destination.stat().st_size<1024:
        raise RuntimeError("FFmpeg não produziu um MP4 válido.")
    return str(destination)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="FRAME STUDIO scene assembler")
    parser.add_argument("manifest"); parser.add_argument("output")
    parser.add_argument("--fps",type=int,default=24); parser.add_argument("--width",type=int,default=1280); parser.add_argument("--height",type=int,default=720)
    args=parser.parse_args()
    print(assemble(args.manifest,args.output,args.fps,args.width,args.height))
