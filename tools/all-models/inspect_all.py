import bpy, sys, json, os, glob
BLENDER = "/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender"
files = [
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T011724.902650108Z-15-Ann_v1.11_Public.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T010944.394386151Z-11-milking_machine_-_v1.03_auMRVjL.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T012015.703477615Z-17-milking_machine_-_v1.02.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T010730.455452597Z-9-Speculum.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T011258.015015859Z-14-Fusta.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T011045.971987371Z-12-Cum_Geometry_v3_by_Ren_Ceifer.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T005654.459786345Z-0-candyshop_candycorn_1_0_0.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T005757.567774144Z-1-yeahgal_v2.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T010033.941397608Z-4-yeahboy.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T010309.378239299Z-6-HTST.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T010559.563231068Z-7-HTST_XEc2G42.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T010712.710408734Z-8-Rahkasa.blend",
"/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T005844.507513165Z-3-OWTBP_ywjBsWZ.blend",
]
for f in files:
    print("FILE:", f, flush=True)
