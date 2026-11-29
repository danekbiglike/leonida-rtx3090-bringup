"""Locate short high-FPS windows and compare the blue panel/red sign in both same-binary walks."""
import csv
import json
import statistics
import sys
from bisect import bisect_left
from pathlib import Path
from PIL import Image,ImageDraw


def dataset(folder):
    route=json.loads((folder/"profile.json").read_text())["route"]
    native=Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    pictures=sorted(p for p in (native/"approach-views").glob("*.jpg") if route["start_image"]<=p.name<=route["end_image"])
    frames=list(csv.DictReader((folder/"frames.csv").open()))
    times=[round(float(r["elapsed_s"])*1e6) for r in frames]
    draws=[int(r["draw_calls"]) for r in frames]
    assert len(frames)==route["presents"] and times==sorted(times)
    return route,pictures,times,draws


def window(times,draws,a,b):
    lo=bisect_left(times,a);hi=bisect_left(times,b)
    v=draws[lo:hi]
    return dict(from_seconds=a/1e6,to_seconds=b/1e6,presents=len(v),fps=round(len(v)*1e6/(b-a),3),
                median_draws=statistics.median(v),minimum_draws=min(v),maximum_draws=max(v),
                below_100=sum(x<100 for x in v),below_1000=sum(x<1000 for x in v))


def measure(q,out):
    out.mkdir(exist_ok=True)
    sheet=Image.new("RGB",(960,600),(20,24,27));d=ImageDraw.Draw(sheet)
    result={}
    for row,(name,short) in enumerate((("indexed-a","slower"),("indexed-b","faster"))):
        route,photos,times,draws=dataset(q/name)
        length=round(route["seconds"]*1e6)
        # [a,b): maxima can occur immediately after the right endpoint crosses a present.
        # Also include window placements before and after a present leaves the left edge.
        candidates={0,length-5_000_000}
        for t in times:
            for a in (t,t+1,t-5_000_000,t-5_000_000+1):
                if 0<=a<=length-5_000_000: candidates.add(a)
        peak=max(sorted(candidates),key=lambda a:bisect_left(times,a+5_000_000)-bisect_left(times,a))
        selected=photos[7:9]
        bounds=[(int(p.stem)-int(photos[0].stem))*1000 for p in selected]
        result[short]=dict(walk=window(times,draws,0,length),best_five=window(times,draws,peak,peak+5_000_000),
            panel=window(times,draws,*bounds),panel_boundaries=[p.name for p in selected])
        for column,p in enumerate(selected):
            left=column*480;top=row*300
            with Image.open(p) as im:sheet.paste(im.convert("RGB").resize((480,270)),(left,top+28))
            d.text((left+6,top+7),f"{short.title()} walk    panel {'start' if column==0 else 'end'}    {bounds[column]/1e6:.3f} s",fill="white")
    sheet.save(out/"panel-boundaries.jpg",quality=91)
    (out/"matched-panel.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    measure(*(Path(arg) for arg in sys.argv[1:]))
