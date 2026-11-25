#!/usr/bin/env python3
"""Convert published images and cellular ROI masks, retaining missing labels.

No wound closure labels are invented after the last published annotation.
Original image intensity is scaled by its integer dtype range, never future fitted.
"""
from pathlib import Path
import argparse,hashlib,io,json,re,tarfile
import numpy as np
import tifffile
from PIL import Image
from scipy.io import loadmat
from ca_jepa.data import Trajectory,save_trajectories


def file_sha256(path):
    digest=hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda:handle.read(1<<20),b""): digest.update(block)
    return digest.hexdigest()


def convert(path,record,image_size,clock="metadata"):
    name=path.name.removesuffix(".tar.gz")
    frames={}; areas={}; params=None; source_shapes=set(); segmentation_shape=set(); corrupt_images=[]; corrupt_labels=[]; all_image_indices=[]; metadata_errors=[]
    # Streaming tar traversal keeps one raw image/ROI in memory.
    with tarfile.open(path,"r|gz") as archive:
        for member in archive:
            if not member.isfile(): continue
            short=member.name
            if short.endswith("experimentParams.mat"):
                try:
                    if member.size>1_000_000: raise ValueError(f"Unexpected metadata size {member.size} bytes; exceeds 1 MB schema bound")
                    params={k:v for k,v in loadmat(io.BytesIO(archive.extractfile(member).read()),simplify_cells=True).items() if not k.startswith("__")}
                except Exception as error:
                    metadata_errors.append({"member":member.name,"bytes":member.size,"error":str(error)})
            elif re.search(r"/images/\d+\.tif$",short):
                index=int(Path(short).stem)
                all_image_indices.append(index)
                payload=archive.extractfile(member).read()
                try:
                    array=tifffile.imread(io.BytesIO(payload))
                    if array.ndim!=2 or not np.issubdtype(array.dtype,np.integer): raise ValueError("Expected scalar integer microscope pixels")
                    source_shapes.add(tuple(array.shape))
                    max_value=float(np.iinfo(array.dtype).max)
                    resized=Image.fromarray(array.astype(np.float32)/max_value,mode="F").resize((image_size,image_size),Image.Resampling.BILINEAR)
                    frames[index]=np.asarray(resized,dtype=np.float32).clip(0,1)[None]
                except Exception as error:
                    corrupt_images.append({"frame_index":index,"bytes":len(payload),"error":str(error)})
            elif re.search(r"/ROI/\d+_roi\.mat$",short):
                index=int(Path(short).stem.split("_")[0])
                payload=archive.extractfile(member).read()
                try:
                    roi=loadmat(io.BytesIO(payload))["ROI"]
                    if roi.ndim!=2 or not np.isin(roi,[0,1]).all(): raise ValueError("ROI must be a binary cellular-region mask")
                    segmentation_shape.add(tuple(roi.shape));areas[index]=int(np.count_nonzero(roi==0))
                except Exception as error:
                    corrupt_labels.append({"frame_index":index,"bytes":len(payload),"error":str(error)})
    if not frames: raise ValueError("No decodable images")
    if not params and clock=="metadata": raise ValueError("Unusable acquisition timing metadata")
    if len(source_shapes)!=1 or len(segmentation_shape)!=1 or source_shapes!=segmentation_shape: raise ValueError("Changing ROI extent or incompatible image/ROI sizes")
    first=min(all_image_indices);indices=list(range(first,max(all_image_indices)+1))
    if first not in areas or areas[first]<=0: raise ValueError("Initial wound area missing or zero")
    frame_offsets=(np.asarray(indices)-first).astype(np.float32)
    step_minutes=float(params["timePerFrame"]) if params and "timePerFrame" in params else None
    pixel_size=float(params["pixelSize"]) if params and "pixelSize" in params else None
    times=frame_offsets if clock=="index" else frame_offsets*step_minutes/60
    target_mask=np.array([i in areas for i in indices]);target=np.array([areas[i]/areas[first] if i in areas else 0 for i in indices],np.float32)
    condition=record["sample_id"]
    metadata=np.array([float(condition.startswith("MDCK")),float("HGF" in condition),float("PHA" in condition)],np.float32)
    trajectory=Trajectory(name,name,name,condition,times,np.stack([frames.get(i,np.zeros((1,image_size,image_size),np.float32)) for i in indices]),target,target_mask,np.array([i in frames for i in indices]),metadata,source="GigaDB:10.5524/100118; published ROI-derived development endpoint; "+("acquisition-index" if clock=="index" else "archive-metadata-clock")).validate()
    audit={"movie_id":name,"condition":condition,"acquisition_name_prefix":name.split("_")[0],"independence":"movie-level development unit; preparation/donor independence unverified","image_count":len(frames),"timeline_positions":len(indices),"first_frame_index":first,"corrupt_images":corrupt_images,"corrupt_labels":corrupt_labels,"absent_image_indices":sorted(set(indices)-set(all_image_indices)),"label_count":int(target_mask.sum()),"label_frame_indices":sorted(areas),"clock":clock,"clock_units":"acquisition steps" if clock=="index" else "unverified archive hours","metadata_errors":metadata_errors,"metadata_conflict":"MDCK CIL describes15.7min/0.879um while readable processed metadata gives14.5min/1.24um; no verified reconciliation" if condition.startswith("MDCK") else None,"first_time_hours":0.,"last_image_time_hours":float(frame_offsets[-1]*step_minutes/60) if step_minutes is not None else None,"last_label_time_hours":float(frame_offsets[np.flatnonzero(target_mask)[-1]]*step_minutes/60) if step_minutes is not None else None,"time_per_frame_minutes":step_minutes,"pixel_size_um":pixel_size,"original_shape":list(next(iter(source_shapes))),"image_size":image_size,"endpoint":"number of zero pixels in published cellular ROI / baseline zero-pixel count","initial_wound_pixels":areas[first],"counts_available":False,"raw_archive":str(path),"raw_sha256":file_sha256(path),"source_url":record["url"],"experiment_params":{k:np.asarray(v).tolist() for k,v in (params or {}).items()},"missing_label_policy":"mask; never impute closure or interpolate"}
    return trajectory,audit


def main():
    p=argparse.ArgumentParser();p.add_argument("--source",default="data/public/source");p.add_argument("--output",default="data/public/processed");p.add_argument("--image-size",type=int,default=64);p.add_argument("--allow-partial",action="store_true");p.add_argument("--clock",choices=["metadata","index"],default="metadata");args=p.parse_args()
    root=Path(args.source);out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    records={r["file_name"]:r for r in json.loads((root/"gigadb_files.json").read_text())["data"]["data"] if r["file_name"].endswith(".tar.gz")}
    trajectories=[];audit=[];failures=[]
    for filename,record in sorted(records.items()):
        path=root/filename
        if not path.exists() or path.stat().st_size!=record["file_size"]:
            failures.append({"movie_id":filename,"reason":"archive unavailable or incomplete"});continue
        try:
            tr,report=convert(path,record,args.image_size,args.clock);trajectories.append(tr);audit.append(report)
            print(json.dumps({k:report[k] for k in ("movie_id","image_count","label_count","time_per_frame_minutes","last_label_time_hours")}),flush=True)
        except Exception as exc:failures.append({"movie_id":filename,"reason":str(exc)})
    (out/"acquisition_audit.json").write_text(json.dumps({"expected_movies":31,"converted_movies":len(trajectories),"failures":failures,"movies":audit},indent=2)+"\n")
    if failures and not args.allow_partial: raise RuntimeError("Incomplete dataset; see acquisition_audit.json. --allow-partial explicitly labels partial conversion")
    if not trajectories: raise RuntimeError("No usable movies")
    save_trajectories(trajectories,out)
if __name__=="__main__":main()
