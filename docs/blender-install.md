# Blender install — staged, not yet remotely staged

## Installed on the Muse Linux VM (verified)

- Version: **Blender 5.2.0 LTS** (build 2026-07-14, hash fbe6228777e7)
- Install path (VM, persistent home): `~/workspace/blender/blender-5.2.0-linux-x64/blender`
- Tarball on VM: `~/workspace/blender/blender-5.2.tar.xz`, 384,441,228 bytes
- SHA-256 (tarball): `96f6c181a30f4950607839dc84d42a354b250d8a0231b098b59b7bc69c351c48`
- Version check: `blender --version` returns Blender 5.2.0 LTS (verified).
- Smoke test: headless Workbench render of a 64x64 cube completed and saved
  `blender/smoke/cube.png` (3.7 KB). EGL warnings appeared but did not fail
  the render. A full Lae'zel blend render was NOT run here — an earlier
  full-blend render was OOM-killed (exit 137) on this 7.7 GB RAM VM, so
  start small and use the original-first check script, not a full render,
  on this machine.
- VM at install time: Ubuntu, 4 vCPUs, 7.7 GB RAM total, ~0.5-0.65 GB
  available during the test, 143 GB free disk on /home/hatch.
- Note on latest version: blender.org's 5.2 release page lists **5.2.3 LTS
  (22 Oct 2026)** as the newest 5.2 LTS. The 5.2.0 install here matches the
  pipeline already used (Blender 5.2 measurements) and is the version
  verified above. Upgrading to 5.2.3 is the same LTS line and can be done
  by downloading its official Linux tarball and re-running the checks;
  it was NOT downloaded here to avoid guessing a URL.

## Run it

```sh
~/workspace/blender/blender-5.2.0-linux-x64/blender --version
~/workspace/blender/blender-5.2.0-linux-x64/blender --background --python tools/blender5/original_first_check.py -- <blend> <outdir>
```

## Staging in pieces (local, ready — remote staging NOT yet complete)

- Pieces: 25 pieces, 15 MiB each except part24 (6,953,868 bytes),
  in `~/workspace/blender/staging-pieces/`
  (`blender-5.2.0-linux-x64.tar.xz.part00` … `.part24`).
- Manifest with per-piece SHA-256: `docs/blender-staging-manifest.md`
  (this repo, text only).
- Reassembly (verified on the VM — reassembled checksum matched the
  original tarball exactly):

```sh
cat blender-5.2.0-linux-x64.tar.xz.part* > blender-5.2.0-linux-x64.tar.xz
sha256sum blender-5.2.0-linux-x64.tar.xz
# must equal 96f6c181a30f4950607839dc84d42a354b250d8a0231b098b59b7bc69c351c48
tar -xJf blender-5.2.0-linux-x64.tar.xz
```

## Staging routes — what actually worked

- GitHub snapshot push in pieces: **FAILED, as expected.** A test push of
  part00 alone was rejected locally with:
  `snapshot file ... is not UTF-8: invalid utf-8 sequence of 1 bytes
  from index 0`. No binary piece is in the repo. Snapshot push only
  accepts UTF-8 files, so binary Blender pieces cannot be staged this way.
- TeraBox: **NOT completed.** Uploading to Jay's TeraBox needs Jay
  signed in in a browser (his account, Google sign-in, 'nsfw models'
  folder). A generic subagent cannot operate a live browser, and no
  password or bypass was used. The 25 pieces above are ready to upload
  from `~/workspace/blender/staging-pieces/` when Jay is in the browser.
- GitHub Release / Git LFS: **NOT established, NOT completed.** No
  release route was verified as already existing for this repo, and
  release-asset upload is not in the reviewed read set. This is the
  recommended remote route (a release asset holds a 367 MB tarball in
  one file, no splitting needed), but it needs a parent/eligible agent
  or Jay to create the release — it is NOT claimed as done here.

## Bottom line

Blender IS running on the VM. Blender is NOT staged in the repo
(only this text manifest and install doc are). Remote staging is
blocked on: TeraBox sign-in in person, or a GitHub Release created
outside the snapshot-push route.
