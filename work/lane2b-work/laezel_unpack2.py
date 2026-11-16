# Unpack the 17 packed-but-never-unpacked nested-group images found by v4
# (15 FILE + 4 UDIM missing minus 2 with no packed data anywhere).
# Streams packed bytes to disk; loads no pixels. Original .blend never saved.
import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
NAMES = ["BG3 Skin Details.jpg", "DraconicBloodline_Wrinklemap_4_Normal.png",
 "Hotdog Jizz Diffuse.jpg", "SKIN_Shared_DraconicBloodline_BMA.DDS",
 "SKIN_Shared_DraconicBloodline_Wrinklemap_MSKA.tif",
 "Skin_Atlas_Head_SHR_Makeup_A_MSK2.DDS", "Skin_Atlas_Head_SHR_Tattoo_A_MSK1.DDS",
 "Skin_Atlas_Head_SHR_Tattoo_B_MSK1.DDS", "Skin_Atlas_Head_SHR_Tattoo_C_MSK1.dds",
 "Skin_Atlas_Head_SHR_Tattoo_E_MSK1.dds", "Skin_Atlas_Head_UNI_Makeup_A_MSK2.DDS",
 "Skin_Atlas_Head_UNI_Tattoo_A_MSK1.DDS", "Skin_Atlas_MSK.DDS",
 "Stockings A_<UDIM>.jpg", "Stockings B_<UDIM>.jpg", "Stockings C_<UDIM>.jpg",
 "UDIM_Mask.<UDIM>.png",
 "Fabric01_disp.jpg", "MK_Fabric_Pattern_Vol2_09-Height.png"]
for name in NAMES:
    im = bpy.data.images.get(name)
    if im is None:
        print("UNPACK2_NOFILE", repr(name), flush=True); continue
    print("UNPACK2", repr(name), "source", im.source, "packed", bool(im.packed_file), flush=True)
    if im.packed_file is None:
        print("UNPACK2_NODATA", repr(name), flush=True); continue
    try:
        im.unpack(method='USE_LOCAL')
        print("UNPACK2_OK", repr(name), flush=True)
    except Exception as e:
        print("UNPACK2_FAIL", repr(name), repr(e), flush=True)
print("UNPACK2_DONE", flush=True)
