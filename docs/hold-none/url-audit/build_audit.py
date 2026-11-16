#!/usr/bin/env python3
"""Build url-audit.csv, url-audit.md, all-urls-todo.json, all-urls-todo.md.
One dataset -> all files, so counts always add up. UTF-8 text only, no binary.
URL rules: a URL appears here ONLY if it was recovered verbatim from a
workspace manifest or a repo manifest. Everything else is URL NOT RECOVERED.
"""
import csv, json, os
OUT = os.path.expanduser("~/workspace/hold-none-work/url-audit")
os.makedirs(OUT, exist_ok=True)
NR = "URL NOT RECOVERED"
# fields: name, batch, url, creator, licence, size, status, on_disk, repo, next_step
# status vocabulary (only these 8):
#  landed_repo_metadata | wired_device_only | downloaded_not_wired |
#  downloaded_not_menu | partial | failed | not_started
R = []
def add(name, batch, url, creator, lic, size, status, on_disk, repo, nxt):
    R.append({"id": len(R)+1, "name": name, "batch": batch,
              "url": url if url else NR, "creator": creator, "licence": lic,
              "size": size, "status": status, "on_disk_path": on_disk,
              "repo_path": repo, "next_step": nxt})

# ---------------- Batch A ----------------
add("Colette Tatou 2.0", "A (also G duplicate)", None, "Gladiatus13", "NOT STATED",
    "293.05 MB", "failed", "",
    "", "URL RECOVERY FIRST, then single-file retry. Page states a bare-skin base (nude body with masking layers). Do not download twice (also in G).")
add("Amy Wong", "A", None, "TheSpig", "NOT STATED", "551.61 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry after Colette in Batch A order, one file at a time.")
add("Thog", "A", None, "TheSpig", "NOT STATED", "309.14 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry after Amy Wong, one file at a time.")
add("Bulma NEW V2 + Old (banchouforte)", "A; Bulma + proportions 10", None, "banchouforte",
    "NOT STATED", "V2 480.72 MB + Old 155.47 MB", "not_started", "", "",
    "DO NOT DUPLICATE the running Bulma retry job. KEEP BOTH versions, private use only, never shared. Retry only after that job reports, one file at a time.")
add("Chi-Chi and Videl REMAKE", "A", None, "banchouforte", "NOT STATED", "487.92 MB",
    "not_started", "", "", "URL RECOVERY FIRST, then retry after Thog, one file at a time. Note: futa tag in source.")
# ---------------- Batch B (17 named entries; source link-count says 15 links/14 unique - see audit notes) ----------------
add("CandyShop candycorn", "B", None, "crute", "CC BY-NC-SA 4.0", "130 KB (site) / 132,748 bytes on disk",
    "landed_repo_metadata", "browser_downloads/sess-1454347494/candyshop_candycorn_1_0_0.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Wiring still owed: none for the menu entry itself; per-character physics profile is defaults only until Jay confirms in a preview.")
add("CandyShop lollipop", "B", None, "crute", "NOT STATED", "175.42 KB", "failed", "", "",
    "URL RECOVERY FIRST, then retry as Batch B head (candycorn already landed), one file at a time.")
add("CandyShop candycane", "B", None, "crute", "NOT STATED", "361.08 KB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry after lollipop, one file at a time.")
add("CandyShop popsicle", "B", None, "crute", "NOT STATED", "515.78 KB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry after candycane, one file at a time.")
add("Laa Laa (Slendytubbies)", "B", None, "Mtoon", "NOT STATED", "2.69 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch B order, one file at a time. Female not stated in tags shown.")
add("Dipsy (Slendytubbies)", "B", None, "Mtoon", "NOT STATED", "3.55 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch B order, one file at a time.")
add("Tinky Winky (Slendytubbies)", "B", None, "Mtoon", "NOT STATED", "3.65 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch B order, one file at a time.")
add("Po (Slendytubbies)", "B", None, "Mtoon", "NOT STATED", "5.7 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch B order, one file at a time.")
add("Edith Up", "B", None, "JawSFM via Norman_Reedus", "NOT STATED", "16.13 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch B order, one file at a time.")
add("Crusher", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch B links), then retry in Batch B order, one file at a time.")
add("Hara", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch B links), then retry in Batch B order, one file at a time.")
add("Droid Lady", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch B links), then retry in Batch B order, one file at a time.")
add("Mileena", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED (+ 835 MB textures noted in retry-queue.md)",
    "not_started", "", "", "URL AND SIZE RECOVERY FIRST (from original Batch B links), then retry in Batch B order, one file at a time.")
add("Marl", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch B links), then retry in Batch B order, one file at a time.")
add("PeaBlaze (Batch B)", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL RECOVERY FIRST. Confirm whether this is the same project as Batch C PVZ PeaBlaze before downloading; do not download twice if it is.")
add("Leela", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch B links), then retry in Batch B order, one file at a time.")
add("Kefla", "B", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch B links), then retry in Batch B order, one file at a time.")
# ---------------- Batch C (19) ----------------
add("Cheelai", "C", None, "DistantThunder01", "NOT STATED", "59.27 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time.")
add("KM Eve and Evan Probe", "C", None, "IronGut", "NOT STATED", "18.9 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time. Note: Female/Male/Futa, anthro/humanoid/robot.")
add("spikeDk", "C", None, "Sakana", "NOT STATED", "172.43 MB", "not_started", "", "",
    "URL RECOVERY FIRST. Flagged: NON-RIGGED bodyparts item, NOT a rigged character; download only if still wanted as parts.")
add("Carnage Marvel Tokon", "C", None, "grain", "NOT STATED", "52.33 MB", "not_started", "", "",
    "URL RECOVERY FIRST. Flagged: MALE character, NOT an adult female character; download only if still wanted.")
add("Servant-Chan", "C", None, "Cheeseboi", "NOT STATED", "84.87 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order (basic rig), one file at a time.")
add("Momo Yaoyorozu IK+Rigify", "C", None, "leonite", "CC BY-ND", "58.66 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time.")
add("Kyoka Jiro", "C", None, "leonite", "NOT STATED", "45.28 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time.")
add("Teeth and Tongue Mesh Pack", "C", None, "baloonyboi", "Beerware", "4.71 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time. Resource, NOT a character.")
add("Thicc Miss Circle", "C", None, "8bit-After-Dark", "NOT STATED", "12.42 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time.")
add("Fishnet Material", "C", None, "RenCeifer", "CC BY-NC", "155.13 KB", "failed", "", "",
    "URL RECOVERY FIRST, then retry as Batch C head (smallest file, failed on CDN), one file at a time. Clothing/material, NOT a character.")
add("Rumi Usagiyama / Mirko (kirigame_5)", "C", None, "kirigame_5", "NOT STATED", "49.82 MB",
    "not_started", "", "", "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time. Different project from the leonite Rumi below.")
add("Mina Ashido", "C", None, "leonite", "NOT STATED", "15.11 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time.")
add("Roku God of Nothing", "C", None, "Cabot", "NOT STATED", "139.19 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order (Auto Rig Pro), one file at a time. Female demon/oni.")
add("Tsuyu Asui", "C", None, "leonite", "NOT STATED", "32.65 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time.")
add("Charmcaster", "C (also D duplicate)", None, "WU The Wise", "CC BY-SA", "15.2 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry once only (appears in both C and D; do NOT download twice). Auto Rig Pro.")
add("Tickle Chair", "C", None, "Clairvaux", "Beerware", "94.02 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time. Prop, NOT a character.")
add("Ghostface Female", "C", None, "Vibinz_Art", "NOT STATED", "176.04 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time.")
add("PVZ PeaBlaze", "C", None, "unknown35412412412", "NOT STATED", "83.08 MB", "not_started", "", "",
    "URL RECOVERY FIRST. Page states fully rigged with a fully nude alternate (NOT visually verified). Confirm vs Batch B PeaBlaze before downloading.")
add("Rumi Usagiyama IK+Rigify (leonite)", "C", None, "leonite", "NOT STATED", "7.21 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch C smallest-first order, one file at a time. Different project from the kirigame_5 Rumi above.")
# ---------------- Batch D (8 new) ----------------
add("Android 18", "D", None, "DistantThunder01", "CC BY-SA", "81.84 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch D order (ReVAmped V5), one file at a time.")
add("She Hulk Futa+Female (NinNinja)", "D", None, "NinNinja", "CC0",
    "236.77 MB main / 232.15 MB textures / 431.35 MB female blend / 212.0 MB female textures",
    "not_started", "", "", "URL RECOVERY FIRST, then retry in Batch D order, one file at a time. DIFFERENT project from the Digital Hell She-Hulk in the Amazon group.")
add("KM Gengar", "D", None, "IronGut", "CC0",
    "blend 44.18 MB / textures 4.39 MB / SFM 5.65 MB / unitypackage 57.51 MB", "partial",
    "browser_downloads/sess-1454347494/textures_lzOS7fR.zip (textures only, 4,608,107 bytes)", "",
    "URL RECOVERY FIRST, then retry the SFM file, then blend, then unitypackage, one file at a time. Page Category: Male, NOT an adult female character; textures alone do not make a character.")
add("Meggy Spletzer", "D", None, "Seytunu", "NOT STATED", "62.74 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch D order, one file at a time. Bare-skin STATED on page (she isn't wearing any clothes).")
add("Summer Festival Sombra", "D", None, "GxSombra", "NOT STATED", "294.14 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch D order, one file at a time.")
add("Miasma", "D", None, "BlueRender3D", "NOT STATED", "70.26 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch D order (Dr. Drigg Base 13.2, futa toggles), one file at a time.")
add("Kirill Volkov", "D", None, "ArtherArts3D", "NOT STATED", "73.11 MB", "not_started", "", "",
    "URL RECOVERY FIRST. Flagged: Category Male, NOT an adult female character; download only if still wanted.")
add("Naoe Fujibayashi", "D", None, "misguidedrocket", "CC BY-SA",
    "205.95 MB main / 720.2 MB textures / 56.38 MB moisture", "not_started", "", "",
    "URL RECOVERY FIRST, then retry main file first, then textures, one file at a time.")
# ---------------- Batch E (19 rows: 7 landed/partial files + 12 not-started items; K3RF main folds into the partial row) ----------------
add("Yeah!-Chan gal", "E", None, "NOT STATED in batch report", "CC0", "2,224,563 bytes on disk",
    "landed_repo_metadata", "browser_downloads/sess-1454347494/yeahgal_v2.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Wiring still owed: per-character physics profile (defaults only until Jay confirms in a preview); full moving clip (only a 12-frame action measured).")
add("Yeah!-Chan boy file", "E", None, "NOT STATED in batch report", "CC0", "2,316,541 bytes on disk",
    "downloaded_not_menu", "browser_downloads/sess-1454347494/yeahboy.blend", "",
    "NO MENU ENTRY: male file in a duo set; collection rule is keep existing males, do NOT add more males. Phone GLB exists locally (all-models-work) but stays out of the character menu.")
add("Overwatch Themed Butt Plugs (OWTBP)", "E", None, "Limeless", "NOT STATED", "2,273,490 bytes on disk",
    "landed_repo_metadata", "browser_downloads/sess-1454347494/OWTBP_ywjBsWZ.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Props only; wiring still owed: wire into the Props lab (not yet done) and per-prop physics defaults.")
add("K3RF (extra textures landed; main file missing)", "E", None, "Operfwend", "NOT STATED",
    "extras 4,163,673 bytes on disk; main file size NOT RECOVERED", "partial",
    "browser_downloads/sess-1454347494/Extra_Textures_and_Ease_Menu.zip (textures + Ease Menu only)", "",
    "URL RECOVERY FIRST, then download the MAIN K3RF file, one file at a time; textures alone do not make a character.")
add("Halloween Themed Sex Toys (HTST)", "E", None, "Limeless", "NOT STATED", "10,588,951 bytes on disk",
    "landed_repo_metadata", "browser_downloads/sess-1454347494/HTST.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Props only; wiring still owed: wire into the Props lab and per-prop physics defaults.")
add("Halloween Themed Sex Toys 2 (HTST2)", "E", None, "Limeless", "NOT STATED", "10,883,795 bytes on disk",
    "wired_device_only", "browser_downloads/sess-1454347494/HTST_XEc2G42.blend",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify htst2_phone.glb, measure rig/bones/polys/animations in Blender 5.2, then add device-only menu entry + defaults profile for parent to push. GLB itself stays device-only (see GLB rule).")
add("Rahkasa", "E", None, "TSP172", "CC0", "11,017,893 bytes on disk",
    "wired_device_only", "browser_downloads/sess-1454347494/Rahkasa.blend",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify rahkasa_phone.glb, measure rig (repo measured 975 + 133 bones, 39,563 polys), then add device-only menu entry + defaults profile for parent to push. GLB itself stays device-only.")
add("Halloween Themed Sex Toys 3 (HTST3)", "E", None, "Limeless", "NOT STATED", "10.55 MB", "failed", "", "",
    "URL RECOVERY FIRST, then retry as the next file in the HTST set (HTST + HTST2 landed), one file at a time.")
add("Halloween Themed Sex Toys 4 (HTST4)", "E", None, "Limeless", "NOT STATED", "18.52 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry after HTST3, one file at a time.")
add("Biker Couple", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time.")
add("Miss Danger", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time.")
add("Hornet", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time.")
add("The Boss Remake", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time.")
add("ROKMC-Chan", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time.")
add("Slaanesh prop", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time. Prop, NOT a character.")
add("Desert Gobbo", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time.")
add("Sugar (Batch E)", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL RECOVERY FIRST. Confirm whether this is the same project as Batch G Sugar Dr. Drigg before downloading; do not download twice if it is.")
add("Toru Hagakure", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time.")
add("Hellraiser props", "E", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch E links), then retry in Batch E order, one file at a time. Props, NOT characters.")
# ---------------- Batch F (10) ----------------
add("Anal Candle Holder", "F", None, "Lappkinss", "CC BY-SA", "274.08 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order, one file at a time. Prop/static mesh, NOT a character.")
add("Allay Minecraft", "F", None, "TSP172", "CC BY", "8.89 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order (Revamped 5), one file at a time. Flagged: Minecraft-style, which Jay's filter normally excludes.")
add("K'Ino", "F", None, "Samzan", "CC BY-NC-ND", "310.92 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order (Rigify x AutoRigPro), one file at a time. Alien/monster girl.")
add("Core Chan", "F", None, "TSP172", "CC BY-SA", "8.33 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order (Revamped 5 + eye rig), one file at a time.")
add("O'Pai", "F", None, "Samzan", "NOT STATED", "137.39 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order (Rigify x Rig Creator), one file at a time.")
add("Human Cage", "F", None, "usuarium3D", "CC BY", "14.13 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order, one file at a time. Prop, 1-bone rig.")
add("[NULL] 2.0", "F", None, "NEET", "CC BY-NC-SA", "958.99 KB", "failed", "", "",
    "URL RECOVERY FIRST, then retry as Batch F head (outcome unknown, nothing confirmed), one file at a time. Category Male genital prop, NOT a female character; retry only if still wanted as a prop.")
add("Ahsoka Tano", "F", None, "Matcat", "NOT STATED", "1.31 GB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry LAST in Batch F (largest file), one file at a time.")
add("Kabal Penis", "F", None, "rololo", "NOT STATED", "4.9 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order, one file at a time. Genital prop, NOT a character.")
add("King Spade", "F", None, "BaconatorDeluxe", "NOT STATED", "21.86 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch F smallest-first order (IK blend), one file at a time. Female anthro/monster girl.")
# ---------------- Batch G (8 new) ----------------
add("Grussy rig_tools", "G", None, "justyschultzy", "NOT STATED", "58.03 KB", "failed", "", "",
    "URL RECOVERY FIRST, then retry as Batch G head (outcome unknown, file absent on disk), one file at a time.")
add("Grave bundle", "G", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch G links), then retry in Batch G order, one file at a time.")
add("Nyanlathotep", "G", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch G links), then retry in Batch G order, one file at a time.")
add("Hobkobbo props", "G", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch G links), then retry in Batch G order, one file at a time. Props.")
add("Princess Peach Touring", "G", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch G links), then retry in Batch G order, one file at a time. Nude body STATED on page.")
add("Dara-San", "G (also Replacement 4)", "https://smutba.se/project/864de61e-e81f-406e-8922-018106660026/", "Samzan", "CC BY-SA", "386.67 MB", "not_started", "", "",
    "URL now recovered. Replacement-4 terminal job never started this file; needs a fresh single-file attempt. Do NOT count twice (G and Replacement 4 are the same item until proven otherwise).")
add("Mikiko/Kaito Duo", "G", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch G links), then retry in Batch G order, one file at a time.")
add("Sugar Dr. Drigg", "G", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL RECOVERY FIRST. Confirm whether this is the same project as Batch E Sugar before downloading; do not download twice if it is.")
# ---------------- Batch H (10 projects, URLs recovered) ----------------
add("Ultimate Cum Library v2", "H", "https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/",
    "VRAnimeTed", "NOT STATED", "txt 404 B + main 16.96 MB", "failed", "", "",
    "RETRY FIRST, ALONE, after the CDN limit clears and no other SmutBase download is running: the 404 B txt file first, then the main .blend. Asset library, NOT a character.")
add("NaughTyRig", "H", "https://smutba.se/project/c278fcf4-1ab6-4ceb-be57-8231a4e7fad7/",
    "nekomata", "NOT STATED", "197.4 KB zip", "not_started", "", "",
    "Download after the Ultimate Cum Library txt file, one file at a time. Rig tool, NOT a character.")
add("Toybox: Rigged Insertables", "H", "https://smutba.se/project/d97102bc-f55b-4ff4-abef-fda120463ea5/",
    "crute", "NOT STATED", "14 files, 193.14 KB smallest / 10.99 MB largest", "not_started", "", "",
    "Download in Batch H order, smallest file first inside the project, one file at a time. Props, NOT characters.")
add("D.va set (Overwatch models used in D.va does Overwatch)", "H",
    "https://smutba.se/project/736d2598-5184-4386-8e73-5c1e5a7f8af7/", "Rikolo", "NOT STATED",
    "13 files, 287.39 MB smallest / 739.29 MB largest", "not_started", "", "",
    "Download LAST in Batch H (largest set), smallest file first inside the set, one file at a time. Titled 12 futas + 1 female in source.")
add("KinoPeach / Wii-fit trainer", "H", "https://smutba.se/project/8fe5624b-66f0-4eef-9e71-9a93cde58781/",
    "FristiStains", "NOT STATED", "155.01 MB / 141.23 MB", "not_started", "", "",
    "Download in Batch H order, one file at a time.")
add("Fluid Painter NSFW", "H", "https://smutba.se/project/91fca296-c230-459e-b745-00ae0fed1684/",
    "Miki3dx", "NOT STATED", "8.28 MB", "not_started", "", "",
    "Download in Batch H order, one file at a time. Geometry Nodes add-on, NOT a character.")
add("Domina 1.0", "H", "https://smutba.se/project/80a1c99e-9ec7-43fc-90d8-b1b8c6eec861/",
    "Dzooworks", "NOT STATED", "22.64 MB main + 79.55 MB textures", "not_started", "", "",
    "Download in Batch H order, main file first, then textures, one file at a time. Nude body STATED on page.")
add("Widowmaker Spider v4.6", "H", "https://smutba.se/project/b47d2b44-c636-4732-814d-dadd49dfb65a/",
    "Mavixtious", "NOT STATED", "7.15 MB", "not_started", "", "",
    "Download in Batch H order, one file at a time.")
add("Nyotengu v1.2", "H", "https://smutba.se/project/d9bb21fc-0408-42c5-b43d-55b67087a556/",
    "Mavixtious", "NOT STATED", "3.37 MB main + 30.69 MB textures", "not_started", "", "",
    "Download in Batch H order, main file first, then textures, one file at a time.")
add("Pharah v2.0", "H", "https://smutba.se/project/ef1e3c65-af73-4ade-b710-c0f071aba470/",
    "pharah-best-girl", "NOT STATED", "265.29 MB main (+ 16.29 MB model guide)", "not_started", "", "",
    "Download in Batch H order, main file first, one file at a time.")
# ---------------- Batch J (5) ----------------
add("Metaball Squirt (metaballFluid_Squirt_v1.01)", "J", None, "RenderingButts", "NOT STATED", "3.28 MB",
    "failed", "", "", "URL RECOVERY FIRST, then retry as Batch J head, one file at a time. Resource; the 2B in the thumbnail is NOT included.")
add("Quick Sticky Strings", "J", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch J links), then retry after Squirt, one file at a time.")
add("Tristana", "J", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch J links), then retry in Batch J order, one file at a time.")
add("Nidalee", "J", None, "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "URL AND SIZE RECOVERY FIRST (from original Batch J links), then retry in Batch J order, one file at a time.")
add("Metaball cum", "J", None, "RenderingButts", "NOT STATED", "4.66 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry after Squirt in Batch J order, one file at a time. Resource.")
# ---------------- Batch K (10) ----------------
add("Cream The Rabbit W/ Rouge Suit", "K", None, "TheClashingPrincess", "CC BY-NC-ND", "65.71 MB",
    "not_started", "", "", "URL RECOVERY FIRST, then retry in Batch K smallest-first order, one file at a time.")
add("Lien-Da", "K", None, "MasterManki7777", "NOT STATED", "339.72 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order (Rigify, futa options), one file at a time.")
add("KaiRouge", "K", None, "TwilightV0ids", "NOT STATED", "122.58 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order (page states fully rigged), one file at a time.")
add("Amy the Hedgehog v2", "K", None, "LaZzAM90", "CC0", "54.37 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order (Rigify), one file at a time.")
add("Rouge the Bat (nottanj)", "K", None, "nottanj", "NOT STATED", "239.12 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order, one file at a time. Page states it will not work in 3.x.")
add("Honey The Cat Stylized", "K", None, "Amero The Bnnuy", "NOT STATED", "17.9 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order, one file at a time. Page states wings are not rigged.")
add("rouge the bat (leonite)", "K", None, "leonite", "CC0", "11.85 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order (Rigify), one file at a time. Different project from the nottanj Rouge above.")
add("Amy rose (leonite)", "K", None, "leonite", "CC BY-ND 3.0", "6.72 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order (Rigify), one file at a time.")
add("Rouge The Onahole", "K", None, "BadTumaki", "NOT STATED", "3.61 MB", "failed", "", "",
    "URL RECOVERY FIRST, then retry as Batch K head (CDN unavailable, not confirmed), one file at a time. PROP, 4-bone rig, NOT a character.")
add("KM Rouge Proportions Mod", "K", None, "eXcito", "NOT STATED", "70.41 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in Batch K smallest-first order, one file at a time.")
# ---------------- Batch 3 (10) ----------------
add("Thicc Videl", "Batch 3", "https://smutba.se/project/99d607a4-5c19-4c2d-b033-16734171a7f0/", "Engimaniac", "CC0", "102.15 MB", "failed", "", "",
    "Download with the recovered URL, retry FIRST in Batch 3 (Jay's batch-3 favourite), one file at a time. Mirror SHA256 da1027b7... was reported earlier; re-verify at download.")
add("Da'ree", "Batch 3", "https://smutba.se/project/f4d5b5ea-6366-47b3-a410-484784a69e2f/", "Samzan", "CC BY-SA", "278.27 MB", "failed", "", "",
    "Download with the recovered URL, retry SECOND in Batch 3 (Jay's next favourite after Videl), one file at a time.")
add("Farnese thicc (small file only)", "Batch 3", "https://smutba.se/project/a83f70d2-5efc-478d-ab74-3a784458437d/", "Daelus", "CC BY", "68.06 MB small file (also listed: 124.53 MB, 420.2 MB)", "not_started", "", "",
    "Download with the recovered URL, after Da'ree, small file only, one file at a time.")
add("Valkyrie", "Batch 3", "https://smutba.se/project/d8436093-950b-4671-b29d-13a607067340/", "lacoux3d", "CC BY", "529.32 MB", "not_started", "", "",
    "Download with the recovered URL, in Batch 3 order, one file at a time. Flag: a page comment said textures were not applying right; check in the file.")
add("Bulma (lacoux3d)", "Batch 3", "https://smutba.se/project/ebcb24ea-390e-4603-841d-10340977180c/", "lacoux3d", "CC BY-NC-ND", "425.47 MB", "not_started", "", "",
    "Download with the recovered URL, in Batch 3 order, one file at a time. DIFFERENT Bulma from the banchouforte Bulma; do not confuse them.")
add("Minthara", "Batch 3", "https://smutba.se/project/d9f8b457-16b7-4206-bd88-1700603b3ea8/", "MuscleWomanEnjoyer", "CC BY-SA", "222.27 MB", "not_started", "", "",
    "Download with the recovered URL, in Batch 3 order, one file at a time.")
add("Junker Queen (latest only)", "Batch 3", "https://smutba.se/project/82e52f32-fa21-409e-a88d-58533264095c/", "GREENGRASS", "CC BY-NC-ND", "405.56 MB latest file only", "not_started", "", "",
    "Download with the recovered URL, in Batch 3 order, latest file only, one file at a time.")
add("Nxyara", "Batch 3", "https://smutba.se/project/0f45faeb-d1c5-4d01-be68-08f12d3ca1a7/", "MuscleWomanEnjoyer", "CC BY-NC-ND", "240.24 MB (file spelled Nyxara)", "not_started", "", "",
    "Download with the recovered URL, in Batch 3 order, one file at a time.")
add("Blue Diamond", "Batch 3", "https://smutba.se/project/f8436d7e-ada1-4b5f-bd0d-c06288ac0021/", "Samzan", "CC BY-NC-ND", "275.62 MB", "not_started", "", "",
    "Download with the recovered URL, in Batch 3 order, one file at a time.")
add("Roxanne Wolf", "Batch 3", "https://smutba.se/project/1a2773b7-8d58-49a7-aece-a250b74238d1/", "YogherArts", "CC BY-NC-ND", "27.99 MB + 30.23 MB textures", "not_started", "", "",
    "Download with the recovered URL, in Batch 3 order, one file at a time.")
# ---------------- SmutBase 13 ----------------
add("Adri", "SmutBase 13", "https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/",
    "MilkGuy_3D", "CC BY-NC-ND 4.0", "546.07 MB / 324.11 MB page files; 339,853,206 bytes on disk (rar)",
    "wired_device_only", "browser_downloads/sess-3768164200/Adrii_v5.2.rar",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify adri_phone.glb (85,331,312 bytes, over any snapshot limit anyway), measure rig (repo measured 727 bones, 204,249 polys), then add device-only menu entry + defaults profile for parent to push. GLB stays device-only. Jay's top favourite.")
add("Kiriko, original (SultryRenders)", "SmutBase 13", "https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/",
    "SultryRenders", "CC BY 4.0 on first check; CC BY-NC-ND 4.0 on second check - DISCREPANCY, re-check at download",
    "198.97 MB vs 1.45 GB - DISCREPANCY, re-check at download", "not_started", "", "",
    "Download with the recovered URL, one file at a time, smallest-first among the SmutBase-13 not-yet items after the discrepancy is re-checked on the page. Do NOT count Kiriko Blacked as this file. Test-first Kiriko per Jay.")
add("Lily", "SmutBase 13", "https://smutba.se/project/e81f0dce-95c0-48b1-a7c3-b1d3d4438799/",
    "SultryRenders / MilkGuy_3D - DISCREPANCY, re-check", "CC BY-NC-ND 4.0",
    "1.58 GB vs 1.12 GB - DISCREPANCY, re-check", "not_started", "", "",
    "Download with the recovered URL, one file at a time, after the size/creator discrepancy is re-checked on the page.")
add("Halloween Special", "SmutBase 13", "https://smutba.se/project/ead15e47-2bc7-4a25-8fd2-39fbc724cbba/",
    "SultryRenders", "CC BY 4.0", "202.07 MB", "not_started", "", "",
    "Download with the recovered URL, one file at a time, in SmutBase-13 smallest-first order.")
add("Jessy 2.0", "SmutBase 13", "https://smutba.se/project/19f608d9-7740-4659-9043-8a2d323db8a5/",
    "SussyNSFW", "CC BY-NC-ND 4.0", "26.31 MB file; 27,588,506 bytes on disk",
    "landed_repo_metadata", "browser_downloads/sess-3768164200/Jessy_v2.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Wiring still owed: per-character physics profile (defaults only until Jay confirms in a preview); moving clip (7 actions, all 0 frames measured).")
add("Nasira", "SmutBase 13", "https://smutba.se/project/980f9590-6251-4f90-a5b7-639544b674b0/",
    "Samzan (earlier report said SmolBurger) - re-check", "CC BY-NC-ND 4.0", "385.39 MB", "not_started", "", "",
    "Download with the recovered URL, one file at a time, in SmutBase-13 smallest-first order.")
add("Torin (Thicc Torin + IK Rig)", "SmutBase 13", "https://smutba.se/project/678fb578-0c8e-4c37-935e-4ff38901d52f/",
    "dunkbutt", "CC BY-NC-ND 4.0", "80.36 MB / 80.35 MB", "not_started", "", "",
    "Download with the recovered URL FIRST among SmutBase-13 not-yet items (smallest recovered size), one file at a time.")
add("Qhala Blender Upgrade 1.1", "SmutBase 13", "https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/",
    "AnnoAD", "CC BY-NC-SA 4.0 (earlier check said CC BY-NC 4.0 - re-check)",
    "111.65 MB blend vs 1.32 GB rar + 0.8 MB previews - DISCREPANCY, verify which files are listed before downloading",
    "not_started", "", "", "Download with the recovered URL, one file at a time, after verifying on the page whether the blend, the rar, or both are listed.")
add("Kasumi", "SmutBase 13", "https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/",
    "Arhoangel / uploader GamePlayerFR", "CC BY-NC 4.0", "334.39 MB", "not_started", "", "",
    "Download with the recovered URL, one file at a time, in SmutBase-13 smallest-first order.")
add("Helen Parr", "SmutBase 13", "https://smutba.se/project/26ac3ae3-33a2-4501-b425-e4b2413e9de6/", "JawSFM", "CC BY 4.0", "57.6 MB reworked / 56.05 MB original",
    "not_started", "", "", "Download with the recovered URL, one file at a time, in SmutBase-13 smallest-first order.")
add("Ultimate Kiriko, curvy file only", "SmutBase 13", "https://smutba.se/project/5c11fba8-1a0f-4b8e-a132-1ed48f64382a/", "HentaicoreR18", "CC BY-NC-ND 4.0",
    "212.84 MB curvy file (NOT the 3.22 GB full file)", "not_started", "", "",
    "Download with the recovered URL, the CURVY file only, one file at a time. Do not download the 3.22 GB full file unless Jay says so.")
add("Hilde", "SmutBase 13", "https://smutba.se/project/967ea55c-9d51-44a6-a829-994d2dc2bc01/", "TheDirtDen", "CC BY-NC-ND 4.0", "188.36 MB", "not_started", "", "",
    "Download with the recovered URL (this is the redirected new project page for Hilde), one file at a time.")
add("Build-A-Bod Female only", "SmutBase 13", "https://smutba.se/project/0b8ceb43-a258-4dbf-b867-e07d500f2d70/", "Neroticus", "CC BY 4.0", "4.18 MB female file; 4,386,706 bytes on disk (7z)",
    "wired_device_only", "browser_downloads/sess-3768164200/BuildABod_Female_1_3.7z",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify buildabod_phone.glb (hold-none version 1,659,664 bytes; an older 32 MB export also exists in all-models-work - use the hold-none one and say which), measure rig (repo measured 174 bones, 21,556 polys), then add device-only menu entry + defaults profile for parent to push. Female file only; male file NOT wanted.")
# ---------------- Replacement 4 (new items; Dara-San and Lae'zel already rowed) ----------------
add("Nico Robin", "Replacement 4 (also 16-file job, first)", "https://smutba.se/project/6aeadf7a-9be6-4285-ad47-a0c1abfeb6f6/", "ShaggySculpts", "CC BY-NC-ND", "3.89 MB",
    "failed", "", "", "NEEDS JAY'S WORD for a fresh single-file attempt (terminal job ended in renderer failure; server limit in that job). Then Nico goes FIRST in the 16-file job order, one file at a time.")
add("Vo", "Replacement 4", "https://smutba.se/project/20bf8157-3e5d-4770-ad60-a96c9629d3f3/", "lacoux3d", "CC BY-NC-ND", "787.96 MB", "not_started", "", "",
    "STATUS UNCONFIRMED in the terminal job and no file found on disk, so treated as NOT LANDED. URL now recovered; a fresh single-file attempt still needs Jay's word, one file at a time.")
# ---------------- Melanie-like 4 (Astra rowed below) ----------------
add("Lifeline (Apex)", "Melanie-like 4", "https://smutba.se/project/f3e9b667-04e6-4907-bdb0-79e2c5ba7262/", "Jucypook", "NOT STATED", "78.61 MB update file", "not_started", "", "",
    "Download with the recovered URL, one file at a time. Jiggle bones noted on the page.")
add("Sheva Alomar (main file only)", "Melanie-like 4", "https://smutba.se/project/affd62a4-5c29-4603-b579-f98a7c91e8c0/", "Trunks_MS", "NOT STATED", "144.63 MB main (textures 692.17 MB held back)",
    "not_started", "", "", "Download with the recovered URL, main file only, one file at a time.")
add("Bangalore (Apex)", "Melanie-like 4", "https://smutba.se/project/e09f74b3-a9c8-4b6e-8e26-c4f7763829cc/", "xzCrystal3D", "NOT STATED", "303.5 MB", "not_started", "", "",
    "Download with the recovered URL, one file at a time. Body-morph shapekeys noted on the page.")
# ---------------- Amethyst ----------------
add("Amethyst (the pink one, v1.0.1)", "Amethyst alone", None, "OctoStash", "NOT STATED", "139.93 MB",
    "not_started", "", "", "BLOCKED ON JAY'S ANSWER: Jay has NOT answered whether to retry Amethyst alone or leave Batch 1 paused. Do NOT decide for him. URL recovery also needed before any retry.")
# ---------------- 16-file job (15 new; Nico already rowed; list is believed, not verified - confirm first) ----------------
add("Mei (Overwatch)", "16-file job (also D duplicate note)", None, "NOT STATED", "NOT STATED", "647.95 MB",
    "not_started", "", "", "CONFIRM this is the 16-file job's set against the original job list before retrying. Then retry after Nico in list order, one file at a time. Also noted as a Batch D duplicate; do not download twice if it is the same project.")
add("Yor Forger + Bond", "16-file job", None, "NOT STATED", "CC0", "59.29 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Tsunade", "16-file job", None, "NOT STATED", "CC0", "26.42 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Makima", "16-file job", None, "NOT STATED", "NOT STATED", "96.81 MB main + 604.75 MB textures",
    "not_started", "", "", "CONFIRM the job's set first. Then retry after Nico in list order, main first, one file at a time.")
add("Yoruichi", "16-file job", None, "NOT STATED", "NOT STATED", "1.18 GB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Ashe", "16-file job", None, "NOT STATED", "NOT STATED", "384 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Mercy All-in-One", "16-file job", None, "NOT STATED", "NOT STATED", "898 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Widowmaker All-in-One", "16-file job", None, "NOT STATED", "NOT STATED", "868.89 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Symmetra", "16-file job", None, "NOT STATED", "NOT STATED", "1.01 GB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Marge Simpson", "16-file job", None, "NOT STATED", "NOT STATED", "99.23 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Shego", "16-file job", None, "NOT STATED", "NOT STATED", "177.13 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Harley Quinn G&M", "16-file job", None, "NOT STATED", "NOT STATED", "56.21 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Elsa Firebox", "16-file job", None, "NOT STATED", "NOT STATED", "443.41 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time.")
add("Jessica Rabbit", "16-file job", None, "NOT STATED", "NOT STATED", "1.26 GB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time. Flagged: rig NOT included as listed, so it fails the rig check as listed.")
add("Nicole Watterson", "16-file job", None, "NOT STATED", "NOT STATED", "483.31 MB", "not_started", "", "",
    "CONFIRM the job's set first. Then retry after Nico in list order, one file at a time. DIFFERENT item from the Areola-batch Nicole (20.71 MB); do not confuse them.")
# ---------------- Areola / body-type 10 ----------------
add("Dr. Drigg Fortnite Female Base", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "9.55 MB",
    "not_started", "", "", "URL RECOVERY FIRST, then retry FIRST in this batch (smallest), one file at a time. Areola slider; futa tag. The earlier download job failed in under a minute on the browser side; do NOT retry the same way automatically - use a fresh single-file browser task.")
add("Nicole (thick hourglass)", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "20.71 MB",
    "not_started", "", "", "URL RECOVERY FIRST, then retry second in this batch (smallest-first), one file at a time. DIFFERENT item from 16-file Nicole Watterson.")
add("Danica", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "57.28 MB / 56.03 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in smallest-first order, one file at a time. Thick hourglass.")
add("Sigrid", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "219.72 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in smallest-first order, one file at a time. Huge butt group; futa tag.")
add("Sable Ward (main only)", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "220.82 MB main only",
    "not_started", "", "", "URL RECOVERY FIRST, then retry in smallest-first order, main file only, one file at a time. Thick hourglass.")
add("K/DA Ahri", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "281.93 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in smallest-first order (Rigify), one file at a time. Thick hourglass.")
add("Cydney", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "282.31 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in smallest-first order, one file at a time. Thick hourglass.")
add("Follie", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "367.94 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in smallest-first order, one file at a time. Huge butt group; futa tag.")
add("Mesa Heirloom", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "381.09 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry in smallest-first order, one file at a time. Huge butt group; futa tag.")
add("Hong Meiling BF", "Areola / body-type 10", None, "NOT STATED", "NOT STATED", "445.52 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then retry LAST in this batch (largest), one file at a time. Areola puff controls; futa tag.")
# ---------------- Amazon group ----------------
add("Amazon (Dragon's Crown)", "Amazon group", "https://smutba.se/project/4b1f26cb-2c7a-471b-89cb-6aaeb51019fc/",
    "Overthere", "NOT STATED", "132.37 MB site-listed", "failed", "", "",
    "RETRY FIRST in this group, one file at a time. Failed twice; fresh retry 19:09-19:11 CST unknown; no file anywhere on disk. Aylin and She-Hulk wait behind it.")
add("Dame Aylin, normal ONLY", "Amazon group", None, "NOT STATED", "NOT STATED", "381.98 MB (NOT the futa 384.18 MB file)",
    "not_started", "", "", "URL RECOVERY FIRST. Then download ONLY after Amazon lands, and ONLY the normal file (dame_aylin_normal.7z), one file at a time. She-Hulk waits behind Aylin.")
add("She-Hulk (Digital Hell)", "Amazon group", None, "Digital Hell", "NOT STATED", "661.1 MB (shehulk.7z)",
    "not_started", "", "", "URL RECOVERY FIRST. Then download ONLY after Aylin lands, one file at a time. DIFFERENT project from the NinNinja She Hulk in Batch D.")
# ---------------- Bulma + proportions 10 (9 new; Bulma already rowed) ----------------
add("Spooki", "Bulma + proportions 10", None, "GuacamoleMuffler", "NOT STATED in retry report",
    "8.86 MB site-listed / 9,289,900 bytes on disk", "landed_repo_metadata",
    "browser_downloads/sess-1454347494/Spooki_-_Public_Release.zip",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata (first file of the retry job; job completion itself NOT reported, so confirm the job's state before continuing the batch). Wiring still owed: per-character physics profile (defaults only until Jay confirms); moving clip (0 actions measured). Private use only for phone derivatives.")
add("Lady Annalie (Ann v1.11 Public)", "Bulma + proportions 10", None, "NOT STATED in retry report", "NOT STATED",
    "43.67 MB site-listed / 45,793,332 bytes on disk", "wired_device_only",
    "browser_downloads/sess-1454347494/Ann_v1.11_Public.blend",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: the repo manifest reported Blender 5.2 shape-key errors for this file; a repaired blend exists at hold-none-work/held-back/ann_v111_repaired.blend - verify the repair, verify ann_phone.glb, measure rig/bones/polys, then add device-only menu entry + defaults profile for parent to push.")
add("Kyoko", "Bulma + proportions 10", None, "NOT STATED", "Beerware (live listing; earlier listing said 65.56 MB CC BY-NC)",
    "43.17 MB live (earlier 65.56 MB)", "not_started", "", "",
    "NEEDS A FRESH PERMITTED ATTEMPT: do not auto-retry the old way. URL RECOVERY FIRST (live listing differs from the earlier listing; use the live page), then a fresh single-file browser task, one file at a time, in Bulma-batch smallest-first order.")
add("Robot Policewoman", "Bulma + proportions 10", None, "Engimaniac (live listing; earlier listing said TheMorbidious)",
    "NOT STATED", "120.51 MB live (earlier 23.03 MB)", "not_started", "", "",
    "URL RECOVERY FIRST (live listing differs from the earlier listing; use the live page), then download in Bulma-batch smallest-first order, one file at a time.")
add("Meriem", "Bulma + proportions 10", None, "NOT STATED", "NOT STATED", "180.43 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then download in Bulma-batch smallest-first order, one file at a time. Private use only for phone derivatives (Jay's keep-both/private-only answer).")
add("Tifa (main file only)", "Bulma + proportions 10", None, "NOT STATED", "NOT STATED", "282.87 MB main only",
    "not_started", "", "", "URL RECOVERY FIRST, then download MAIN FILE ONLY (per Jay's keep-both/private-only answer), in Bulma-batch smallest-first order, one file at a time.")
add("Bellara", "Bulma + proportions 10", None, "NOT STATED", "NOT STATED", "315.21 MB live", "not_started", "", "",
    "URL RECOVERY FIRST (live listing), then download in Bulma-batch smallest-first order, one file at a time.")
add("Leifang", "Bulma + proportions 10", None, "NOT STATED", "NOT STATED", "374.27 MB", "not_started", "", "",
    "URL RECOVERY FIRST, then download in Bulma-batch smallest-first order, one file at a time.")
add("Yennefer", "Bulma + proportions 10", None, "NOT STATED", "CC0 live (earlier listing said ColonelYobo CC BY-NC-ND; that Yennefer was NOT FOUND in a separate search)",
    "809.66 MB live", "not_started", "", "",
    "URL RECOVERY FIRST (live listing; do not use the earlier ColonelYobo listing, which was not found again), then download LAST in the Bulma batch (largest), one file at a time.")
# ---------------- Taste board (4 new; Adri/Kiriko/Qhala/Jessy/Kasumi already rowed) ----------------
add("Daldri 2.0", "Taste board (rank 4)", "https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/",
    "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "Download with the recovered URL, in taste-board rank order, one file at a time. Look note only (thicc alien); size/licence to be read from the page at download time, never guessed.")
add("Conduit", "Taste board (rank 5)", "https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/",
    "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "Download with the recovered URL, in taste-board rank order, one file at a time. Look note only (curvy); size/licence to be read from the page at download time.")
add("Melanie Hazelton", "Taste board (rank 6)", "https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/",
    "MsLewd", "CC BY-NC-ND 4.0", "339.19 MB", "not_started", "", "",
    "Download with the recovered URL, in taste-board rank order, one file at a time. Favourite of the extra 5; modified ARP rig, tagged black / poc, female, fit and muscular.")
add("Chun-li Summer", "Taste board (honorary mention)", "https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/",
    "NOT STATED", "NOT STATED", "NOT RECOVERED", "not_started", "", "",
    "Download with the recovered URL, after the ranked 6, one file at a time. Do NOT replace with Chun Li Thick unless Jay says so.")
# ---------------- Downloaded: other batches / primaries / Wolf ----------------
add("Lae'zel (BG3)", "Replacement 4", "https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/", "MuscleWomanEnjoyer", "CC BY-NC-ND",
    "357,197,367 bytes on disk (zip)", "landed_repo_metadata",
    "browser_downloads/sess-3981013177/Laezel.zip",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Phone GLB laezel_real.glb (4,756,452 bytes in repo manifest) is present in the workspace at real-model-demo-v2/laezel_real.glb. Wiring still owed: per-character physics profile (defaults only until Jay confirms); full clip use (real embedded clip frames 1-501, demo excerpt 1-150, clay, 101 of 119 textures missing).")
add("Astra (Valorant)", "Melanie-like 4", "https://smutba.se/project/eac7dd0a-873b-4f16-9da0-b7cdac399445/", "foxxo7D", "NOT STATED in inventory", "13.2 MB main (textures 163.85 MB); 13,839,497 bytes on disk",
    "wired_device_only", "browser_downloads/sess-3768164200/foxxo7d_astra_gndIjvl.blend",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify astra_phone.glb (2,566,172 bytes), measure rig (repo measured Rigify 1,099 bones, body-only 32,314 tris), then add device-only menu entry + defaults profile for parent to push. Moving test so far is AUTHORED keyframes only, not original motion.")
add("Milking machine v1.03", "Batch not reported", None, "NOT REPORTED YET", "NOT REPORTED YET",
    "37,834,254 bytes on disk", "wired_device_only",
    "browser_downloads/sess-1454347494/milking_machine_-_v1.03_auMRVjL.blend",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify milking_v103_phone.glb, measure rig (repo measured Armature 37 bones, 174,176 polys - over the 50k hero phone limit, so the phone version needs a decimate note), then add device-only menu entry + defaults profile for parent to push. Do NOT assign to Batch I/L/M until a job reports it.")
add("Milking machine v1.02", "Batch not reported", None, "NOT REPORTED YET", "NOT REPORTED YET",
    "38,136,240 bytes on disk", "wired_device_only",
    "browser_downloads/sess-1454347494/milking_machine_-_v1.02.blend",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: the repo manifest reported Blender 5.2 shape-key errors for v1.02; a repaired blend exists at hold-none-work/held-back/milking_v102_repaired.blend - verify the repair, verify milking_v102_phone.glb, measure, then add device-only menu entry + defaults profile for parent to push.")
add("Wetness Shader node group only", "Batch not reported", None, "NOT REPORTED YET", "NOT REPORTED YET",
    "97,459 bytes on disk", "downloaded_not_wired",
    "browser_downloads/sess-1454347494/Wetness_Shader_node_group_only_WTx8q5y.zip", "",
    "NOT A CHARACTER: wire its node-group values into the wetness material module in a later job, with a Blender test. No menu entry as a character.")
add("The Wolf + Rig, Women's version", "Sketchfab approved set (also TeraBox Wolf job)", None,
    "Teva (@TerrAxy), rig by LizzyGlizzy Art", "CC Attribution (Sketchfab page)", "37,448,458 bytes on disk (TeraBox zip); GLB inside 35,340,484 bytes; page lists 1.1M tris",
    "wired_device_only", "browser_downloads/sess-1454347494/the-wolf-rig-blender-womens-version-porn.zip",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify wolf_womens_phone.glb (3,342,616 bytes), measure rig/bones/polys in Blender 5.2 (rig confirmed by Jay in Prisma 3D; do not re-flag as unrigged), then add device-only menu entry + defaults profile for parent to push. Heavy for a phone (1.1M tris on the page); phone version must be decimated. Exact Sketchfab page URL is NOT in the recovered manifests - do not guess it.")
add("The Wolf + Rig, Werewolf version (GLB)", "Sketchfab / separate GLB download", None, "NOT STATED",
    "NOT STATED", "35,225,136 bytes on disk (GLB)", "wired_device_only",
    "browser_downloads/sess-1454347494/the_wolf__rig_blender_werewolf_version.glb",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify wolf_werewolf_phone.glb (6,650,388 bytes) and wolf_werewolf_static_phone.glb (3,193,960 bytes), measure rig/bones/polys, then add device-only menu entry + defaults profile for parent to push. Source page URL is NOT in the recovered manifests - do not guess it.")
add("Kiriko Blacked", "Downloaded via another job (NOT SmutBase 13)", None, "SultryRenders",
    "CC BY-NC-ND 4.0 (earlier page view said CC BY 4.0 - DISCREPANCY, re-check)", "208,638,263 bytes on disk (rar)",
    "wired_device_only", "browser_downloads/sess-3768164200/SultryRendersKiriko_Blacked.rar",
    "NOT in repo: phone GLB is device-only",
    "WIRING OWED: verify kiriko_phone.glb (45,585,364 bytes), measure rig (repo measured Rigify 624 + 246 bones, 184,364 polys), then add device-only menu entry + defaults profile for parent to push. This is a DIFFERENT file from SmutBase-13 original Kiriko and from Ultimate Kiriko curvy; do not count it as either.")
add("GoldenThumbs Feminine Humanoid Base Mesh", "Primaries", "https://opengameart.org/content/feminine-humanoid-base-mesh", "GoldenThumbs", "CC0", "609,787 bytes on disk",
    "downloaded_not_wired", "local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend", "",
    "WIRING OWED: this base is UNRIGGED in practice (0 bones; an unfitted Rigify test gave only 16/160 non-empty weight groups). The goldenthumbs_phone.glb in the workspace is a TEST-ONLY rig, not usable. Fit Rigify joints to the real hips/knees/ankles/shoulders/elbows/wrists/neck/head, generate, re-measure weights, then build a real phone GLB and a menu entry. Source URL recovered from the 2026-11-02 transcript (Blender demo-files page).")
add("Blender Studio Human Base Meshes (female only)", "Primaries", "https://www.blender.org/download/demo-files/#assets", "Blender Studio", "CC0",
    "50,643,039 bytes on disk (zip)", "downloaded_not_wired",
    "local-models/primaries/human-base-meshes-bundle-v1.4.1.zip", "",
    "WIRING OWED: pick ONE female mesh from the 107 meshes (0 armatures in the bundle), rig it, then build a phone GLB and a menu entry. A file named studio_female_realistic_phone.glb exists in hold-none-work/phone-glbs, but which mesh/rig it came from is NOT confirmed in the recovered sources - verify it before counting this as wired. Source URL recovered from the 2026-11-02 transcript (MakeHuman system-assets CC0 pack).")
add("MPFB system assets", "Primaries", "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip", "MPFB project", "CC0", "280,737,770 bytes on disk (zip)",
    "downloaded_not_wired", "local-models/primaries/mpfb-system-assets-cc0.zip", "",
    "WIRING OWED: this zip holds 517 skin/eye asset files and NO add-on code, so no MPFB character exists yet. Obtain the MPFB add-on itself, generate a character, then build a phone GLB and a menu entry. Exact source URL is NOT in the recovered manifests - do not guess it.")
# ---------------- Sketchfab approved set (sign-in blocked) ----------------
add("Thick Female base (Sketchfab)", "Sketchfab approved set", None, "NOT STATED", "NOT STATED", "NOT RECOVERED",
    "not_started", "", "", "BLOCKED ON SKETCHFAB SIGN-IN at last check. Do NOT retry until sign-in is actually working. URL, creator, size and licence recovery needed from the original Sketchfab links.")
add("Thick females base (Sketchfab)", "Sketchfab approved set", None, "NOT STATED", "NOT STATED", "NOT RECOVERED",
    "not_started", "", "", "BLOCKED ON SKETCHFAB SIGN-IN at last check. Do NOT retry until sign-in is actually working. URL, creator, size and licence recovery needed from the original Sketchfab links.")
add("Low Poly Female (Sketchfab)", "Sketchfab approved set", None, "NOT STATED", "NOT STATED", "NOT RECOVERED",
    "not_started", "", "", "BLOCKED ON SKETCHFAB SIGN-IN at last check. Do NOT retry until sign-in is actually working. URL, creator, size and licence recovery needed from the original Sketchfab links.")
add("Nicki Minaj (Sketchfab)", "Sketchfab approved set", None, "NOT STATED", "NOT STATED", "NOT RECOVERED",
    "not_started", "", "", "BLOCKED ON SKETCHFAB SIGN-IN at last check. Do NOT retry until sign-in is actually working. URL, creator, size and licence recovery needed from the original Sketchfab links.")
add("Megan Thee Stallion Avatar (Sketchfab)", "Sketchfab approved set", None, "NOT STATED", "NOT STATED", "NOT RECOVERED",
    "not_started", "", "", "BLOCKED ON SKETCHFAB SIGN-IN at last check. Do NOT retry until sign-in is actually working. URL, creator, size and licence recovery needed from the original Sketchfab links.")
# ---------------- Batch I / M attributed on-disk items ----------------
add("Speculum", "Batch M (per on-disk-models.json)", None, "JustFry3D", "CC BY-NC 4.0", "292,889 bytes on disk",
    "landed_repo_metadata", "browser_downloads/sess-1454347494/Speculum.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Prop only; wiring still owed: wire into the Props lab and per-prop physics defaults.")
add("Fusta", "Batch I (per on-disk-models.json)", None, "Vinny_arts (BDSM Vinny Collection)", "CC0 1.0",
    "1,639,292 bytes on disk", "landed_repo_metadata", "browser_downloads/sess-1454347494/Fusta.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Prop only; wiring still owed: wire into the Props lab and per-prop physics defaults.")
add("Cum Geometry v3", "Batch I (per on-disk-models.json)", None, "RenCeifer", "CC BY 4.0", "149,250 bytes on disk",
    "landed_repo_metadata", "browser_downloads/sess-1454347494/Cum_Geometry_v3_by_Ren_Ceifer.blend",
    "content/models.json (device-only entry; phone GLB device-only, NOT a repo file)",
    "DONE for menu metadata. Tool/asset (Geometry Nodes), NOT a character; wiring still owed: wire into the relevant lab module.")

from collections import Counter
counts = Counter(r["status"] for r in R)
total = len(R)
downloaded = sum(counts[s] for s in ["landed_repo_metadata", "wired_device_only", "downloaded_not_wired", "downloaded_not_menu", "partial"])
not_yet = total - downloaded
recovered = sum(1 for r in R if r["url"] != NR)
print("TOTAL", total, "COUNTS", dict(counts), "DOWNLOADED", downloaded, "NOT_YET", not_yet, "URL_RECOVERED", recovered, "URL_NR", total - recovered)
assert total == 200, total
assert counts["landed_repo_metadata"] == 10 and counts["wired_device_only"] == 11
assert counts["downloaded_not_wired"] == 4 and counts["downloaded_not_menu"] == 1 and counts["partial"] == 2
assert counts["failed"] == 13 and counts["not_started"] == 159
assert downloaded == 28 and not_yet == 172 and recovered == 49

with open(os.path.join(OUT, "url-audit.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "name", "batch", "url", "creator", "licence", "size", "status", "on_disk_path", "repo_path", "next_step"])
    w.writeheader()
    for r in R: w.writerow(r)

todo = {
    "schema": "physique-lab.all-urls-todo/1",
    "note": "Persistent to-do list. Private, consensual adult NSFW M-rated sandbox, adults only. Nothing in this file is a model file; model files stay on the user's own machine, private, never in the repo. Every future run returns to THIS list and updates status in place; never recreate it from scratch. A URL appears here only if recovered verbatim from a workspace or repo manifest; otherwise the url field is 'URL NOT RECOVERED' and the URL must come from Jay's original sent links, never guessed.",
    "sources_checked": [
        "Repo mhvnsnt/physics-playground-pwa HEAD 32c2f3057b7972e1757c5aba3e39e3b5df9050a3 (verified via get_file_contents): docs/all-downloads-retry-queue.json, docs/all-downloads-retry-queue.md, docs/batch-inventory.json, docs/batch-inventory.md, docs/all-models-manifest.md, content/on-disk-models.json, content/models.json",
        "Workspace: ~/workspace/taste-board.md, ~/workspace/taste-profile.json, ~/workspace/physique-lab-collection-manifest.md, ~/workspace/nsfw-physics-animation-library.md (recovered SmutBase URLs for Adri, original Kiriko, Lily, Halloween, Jessy, Nasira, Torin, Qhala, Kasumi, Daldri, Conduit, Melanie Hazelton, Chun-li Summer)",
        "Workspace main-chat transcript snapshots in ~/workspace/proactivity/hidden_files/ (messages 2026-11-02 20:59-22:15 UTC): recovered the SmutBase URLs, creators, licences and sizes for Helen Parr, Ultimate Kiriko curvy, Hilde, Build-A-Bod, all of Batch 3 (10), all of Replacement 4 (4), all of Melanie-like 4, plus the primaries source URLs (MPFB CC0 pack, Blender demo-files page, GoldenThumbs OpenGameArt page). Only items that name-match a row already in this list were promoted from the transcripts; other transcript search-result URLs were NOT added as rows (see the transcript-check note in url-audit.md).",
        "Workspace on-disk check 2026-11-02: ~/workspace/browser_downloads/ (25 files), ~/workspace/local-models/primaries/ (3 files), ~/workspace/hold-none-work/phone-glbs/ (16 phone GLBs), ~/workspace/all-models-work/phone-glbs/ (12 phone GLBs), ~/workspace/real-model-demo-v2/laezel_real.glb",
        "Parent task constraints carried forward verbatim: one file at a time, smallest first, SmutBase CDN rule; Amazon -> Aylin normal -> She-Hulk; Videl -> Da'ree; Nico first in the 16-file job; Batch M v1.01 needs Jay confirming the 18+ dialog in person; Kyoko needs a fresh permitted attempt."
    ],
    "counts": {"total_tracked_entries": total, "by_status": dict(counts),
               "downloaded_on_disk_any_form": downloaded, "not_yet_downloaded": not_yet,
               "url_recovered": recovered, "url_not_recovered": total - recovered,
               "repo_metadata_landed_device_only_or_local": counts["landed_repo_metadata"],
               "glb_repo_landed": 0,
               "glb_device_only": "ALL phone GLBs: see glb_rule below. 0 GLBs are repo-landed; the 8 already-in-repo GLBs in examples/ are the only repo GLB files, and they are not batch URLs."},
    "glb_rule": "Binary GLBs cannot go through the repo's UTF-8 snapshot push at all, even under 16 MiB. So NO phone GLB in this list is repo-landed. Repo-landed here means metadata/menu/profile (text) in content/models.json at HEAD. Every phone GLB stays device-only and loads through the app's Load-from-device (IndexedDB) flow until Jay chooses a Git LFS, release-asset, or direct private upload route AND that upload is verified back. That route is NOT verified yet, so it is not claimed.",
    "unitemised_batch_slots_not_urls": [
        {"batch": "Batch I (15 links, 13 new)", "slots_with_no_name_or_url_yet": 11, "note": "13 new minus Fusta and Cum Geometry v3, which on-disk-models.json attributes to Batch I. The running Batch I job had NO RESULT at last check; do not invent its list. New on-disk files Milking machine, Wetness Shader and Ann are NOT assigned to Batch I until a job reports them."},
        {"batch": "Batch L (62 links, 60 unique)", "slots_with_no_name_or_url_yet": 60, "note": "Title seen: 'A Bag Of Baginas: Animatable Vaginas'. The running Batch L job had NO RESULT at last check; do not invent its list."},
        {"batch": "Batch M (10 links, 7 unique)", "slots_with_no_name_or_url_yet": 6, "note": "7 unique minus Speculum, which on-disk-models.json attributes to Batch M. The running Batch M job had NO RESULT at last check; do not invent its list. One Batch M item is v1.01: do NOT proceed past its 18+ dialog without Jay confirming it in person."},
        {"batch": "Link batches sent 17:48-18:21 (5 + 14 + 19 + 8 + 15 + 10 + 8 new, plus 10 sent 18:21)", "slots_with_no_name_or_url_yet": "NOT COUNTED SEPARATELY", "note": "No separate itemised list for these timestamp batches was recovered in the manifests checked. They are treated as the same material as batches A-M above (do NOT double-count them). If the parent holds the original chat links, map them onto this list's URL NOT RECOVERED rows and onto the I/L/M slots, and update this file in place."}
    ],
    "already_in_repo_not_batch_urls": [
        {"name": "Scarlett", "repo": "content/models.json (local, examples/scarlett/Scarlett.glb) + workspace phone GLB hold-none-work/phone-glbs/scarlett_phone.glb (739,108 bytes, 37,985 tris, 1,111 bones, Action.001 frames 1-72, clay fallback)", "status": "landed_repo_metadata + wired_device_only_phone_glb", "wiring_owed": "Parent to push workspace profiles (content/profiles/scarlett.json) and menu entry (menu/scarlett-madelyn-entries.json); phone test and per-character preview confirmation still owed."},
        {"name": "Madelyn", "repo": "content/models.json (local, examples/madelyn/Madelyn.glb) + workspace phone GLB hold-none-work/phone-glbs/madelyn_phone.glb (947,824 bytes, 48,352 tris, 522 bones, Action.001 frames 1-72, clay fallback)", "status": "landed_repo_metadata + wired_device_only_phone_glb", "wiring_owed": "Parent to push workspace profiles (content/profiles/madelyn.json) and menu entry; phone test and per-character preview confirmation still owed."},
        {"name": "Pond", "repo": "content/models.json (local, examples/pond/Pond.glb)", "status": "landed_repo_metadata"},
        {"name": "Ryusan", "repo": "content/models.json (local, examples/ryusan/Ryusan.glb)", "status": "landed_repo_metadata"},
        {"name": "Tobi", "repo": "content/models.json (local, examples/tobi/Tobi.glb)", "status": "landed_repo_metadata"},
        {"name": "Menajerii", "repo": "content/models.json (local, examples/menajerii/Menajerii.glb)", "status": "landed_repo_metadata"},
        {"name": "Megami", "repo": "content/models.json (local, examples/megami/Megami.glb)", "status": "landed_repo_metadata"},
        {"name": "Chatur", "repo": "content/models.json (local, examples/chatur/Chatur.glb)", "status": "landed_repo_metadata"}
    ],
    "next_step_order": [
        "STEP 0 - CONFIRM RUNNING JOBS FIRST: Bulma + proportions retry, Batch I, Batch L, Batch M and the TeraBox Wolf job were all RUNNING at last check (2026-11-02 ~19:10 CST). Confirm each one's current state before starting anything new. Do NOT start a second parallel SmutBase download, and do NOT duplicate a file a running job already landed.",
        "STEP 1 - RECOVERED-URL HEAD, ONE FILE AT A TIME: Batch H Ultimate Cum Library v2 txt file (404 B, https://smutba.se/project/623b84b7-7fe0-4a74-92b1-e28b1695fbbc/) - alone, after the CDN limit clears. Then, in Batch H order: its main .blend, NaughTyRig, Toybox (smallest file first inside the project), Widowmaker Spider, Nyotengu (main, then textures), Fluid Painter, Domina (main, then textures), KinoPeach, Pharah, D.va set (smallest file first, last).",
        "STEP 2 - AMAZON GROUP, IN ORDER: Amazon (https://smutba.se/project/4b1f26cb-2c7a-471b-89cb-6aaeb51019fc/) first. Only after Amazon lands: Dame Aylin NORMAL only (URL recovery first). Only after Aylin lands: She-Hulk Digital Hell (URL recovery first).",
        "STEP 3 - SMUTBASE 13 WITH RECOVERED URLS, SMALLEST FIRST: Torin (80.36 MB), Halloween Special (202.07 MB), Kasumi (334.39 MB), Nasira (385.39 MB), then Qhala, Lily and original Kiriko AFTER their size/licence discrepancies are re-checked on the page. Helen Parr, Ultimate Kiriko curvy and Hilde wait for URL recovery (Step 5).",
        "STEP 4 - TASTE BOARD WITH RECOVERED URLS, RANK ORDER: Daldri 2.0, Conduit, Melanie Hazelton, then Chun-li Summer. Read size/licence from each page at download time; never guess them.",
        "STEP 5 - URL RECOVERY (parent supplies Jay's original sent links; NEVER guess a URL). Once a URL is recovered, update this file in place and download one file at a time, smallest first inside each batch, keeping these constraints: Batch 3 Videl -> Da'ree -> rest (Batch 3 URLs are now recovered, so this batch no longer waits for URL recovery, only for its download constraints); 16-file job Nico FIRST (only after Jay gives the word for a fresh single-file attempt, since the Replacement-4 terminal job failed); Batch F [NULL] 2.0 head, then smallest first; Batch K Rouge Onahole head, then smallest first; Batch J Squirt head, then rest; Batch D Gengar SFM, then rest; Batch E HTST3 -> HTST4 -> rest; Batch A Colette -> Amy Wong -> Thog -> Chi-Chi and Videl REMAKE (Bulma is the running retry job, do not duplicate); Batch C Fishnet head, then smallest first; Batch B lollipop -> candycane -> popsicle -> rest; Batch G rig_tools head, then rest; Areola batch smallest first (Dr. Drigg 9.55 MB -> Nicole 20.71 MB -> Danica -> Sigrid -> Sable Ward -> K/DA Ahri -> Cydney -> Follie -> Mesa Heirloom -> Hong Meiling 445.52 MB) via a FRESH single-file browser task (the old job failed in under a minute; do not retry the same way automatically); Kyoko via a FRESH PERMITTED attempt (live listing, not the old listing); Melanie-like downloads use their recovered URLs in Lifeline -> Sheva Alomar main -> Bangalore order; K3RF main file and Gengar main files (their textures/extras are already on disk).",
        "STEP 6 - BLOCKED ITEMS, ONLY WHEN THEIR BLOCKER CLEARS: Amethyst only if Jay answers retry-or-pause; Vo only with Jay's word for a fresh attempt; Sketchfab 5 only after Sketchfab sign-in actually works; Batch I/L/M slots only when their running jobs report (and Batch M v1.01 only with Jay confirming the 18+ dialog in person); Batch M/Speculum-style attributions only when a job reports them.",
        "STEP 7 - WIRING (for every downloaded file, after download): verify the file (size + opens in Blender 5.2), measure rig/bones/polys/animations, build a phone version (body-mesh-only + decimate + Meshopt where needed, 50k hero tri limit), write the bone map against docs/ik-retarget-map.json, write a defaults-only profile (Jay confirms per character in a preview first), add a device-only menu entry. Then the parent pushes the TEXT files (metadata, profiles, menus, docs, code) with a verified commit and re-reads repo HEAD. The phone GLB itself NEVER goes through the snapshot push; it stays device-only until a verified LFS/release/direct route exists."
    ],
    "update_rule": "Update status in place in this file and in all-urls-todo.md and url-audit.csv together. Never recreate this list from scratch. When a download lands, record the exact on-disk bytes and path. When a menu/profile lands, record the repo path and the HEAD it was verified at. When a URL is recovered, replace 'URL NOT RECOVERED' with the verbatim URL and note the source batch it came from.",
    "entries": R,
}
with open(os.path.join(OUT, "all-urls-todo.json"), "w", encoding="utf-8") as f:
    json.dump(todo, f, ensure_ascii=False, indent=2)
print("WROTE", os.path.join(OUT, "url-audit.csv"), os.path.join(OUT, "all-urls-todo.json"))
# save entries for the md builders
json.dump(R, open("/tmp/audit/entries.json", "w"), ensure_ascii=False, indent=2)
