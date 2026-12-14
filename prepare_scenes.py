from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from PIL import Image, ImageSequence, ImageOps

with ZipFile("Sunrise-V3-assets.zip") as z:
    for name in ("mountain","ocean","lake","countryside"):
        matches=[n for n in z.namelist() if Path(n).name.lower()==name+".gif" and not n.startswith("__MACOSX/")]
        if len(matches)!=1:
            raise ValueError(f"Expected one {name}.gif; archive contains {z.namelist()}")
        with Image.open(BytesIO(z.read(matches[0]))) as im:
            frames=list(range(im.n_frames))
            if len(frames)<2:
                raise ValueError(f"{name} has fewer than two frames")
            count=min(24,len(frames))
            indices=[round(i*(len(frames)-1)/(count-1)) for i in range(count)]
            dest=Path("app/src/main/assets/scenes")/name
            dest.mkdir(parents=True,exist_ok=True)
            for i,index in enumerate(indices):
                im.seek(index)
                rgb=im.convert("RGB")
                rgb=ImageOps.fit(rgb,(960,540),method=Image.Resampling.LANCZOS,centering=(.5,.5))
                rgb.save(dest/f"{i:03}.jpg",quality=91,optimize=True)
            print(name,im.n_frames,"source frames;",count,"packaged frames")
