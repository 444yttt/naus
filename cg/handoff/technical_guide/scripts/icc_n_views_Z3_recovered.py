"""Display P3 -> sRGB (ICC relative colorimetric) for the two added 1086x1448 photos; run in handoff_dataset with out_Z3/n0x_src.jpg present.
(recovered verbatim from the 2026-11-04 session log, 10:06Z; it was run inline and never saved.
 Paths are those of that session: /work/new = scratch folder holding n03_src.jpg/n04_src.jpg and the fits.)"""
from PIL import Image,ImageCms
import io
for n in ['n03','n04']:
    im=Image.open(f'out_Z3/{n}_src.jpg');icc=im.info.get('icc_profile')
    src=ImageCms.ImageCmsProfile(io.BytesIO(icc));print(n,ImageCms.getProfileDescription(src).strip())
    out=ImageCms.profileToProfile(im,src,ImageCms.createProfile('sRGB'),renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,outputMode='RGB')
    out.save(f'images/photos_srgb/{n}.png');print(out.size)
