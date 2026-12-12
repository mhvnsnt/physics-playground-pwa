# Runner disk fix — physics-playground-pwa (prepared 2026-12-05 evening)

## Verified facts
- EVERY recent PP run on main failed "No space left on device": CI #960 + deploy #510
  on b7a2c23 (PR #309), CI #958 + deploy #509 on 4ebec854 (#308), CI #956 + deploy #508
  on 92103214 (#307). Jobs die in seconds at setup/checkout — not test failures.
- Both workflows are `runs-on: self-hosted` (read from the repo 2026-12-05):
  ci.yml (node --test + Playwright e2e that runs `npx playwright install --with-deps
  chromium` EVERY run) and deploy.yml (checkout with LFS + rsync stage + wrangler).
- Runner name (from Actions): actions-runner-ppp, user ubuntu.
- The Bannon Oracle VM (bannon-oracle-vm, 132.145.194.139) had its root FS stretched
  on 2026-12-05 morning: 290 GB total, 98 GB free, Bannon Deploy #182 green.
  PP runs still died that evening — so either a different mount filled up, the runner
  filled its own _work/_temp/cache during the day's 6+ runs, or actions-runner-ppp
  does NOT live on that VM. WHICH machine ppp lives on is NOT yet verified.

## Access routes — tried 2026-12-05 evening from the agent box
- Direct SSH to ubuntu@132.145.194.139: blocked by the egress proxy.
- SSH via proxy CONNECT: reaches the VM's SSH server, but this box's key
  (~/.ssh/id_ed25519) is NOT authorized — "Permission denied (publickey)".
  No other key exists on this box.
- No OCI CLI / no ~/.oci config on this box. Tailscale not joined.
- ESTABLISHED route (used 2026-12-04 and for the 2026-12-05 growpart stretch):
  Oracle Cloud console in the browser (signed in, MFA push to the boss's phone)
  → Compute → bannon-oracle-vm → Run Command. This is the route to use.
  If the Run Command output shows a healthy disk on that VM, then ppp lives
  elsewhere — check the Actions job page for the runner's machine/hostname
  details and fix it on that box instead.

## Step 1 — diagnose (paste into Oracle Run Command; report-only, deletes nothing)
```bash
echo '=== df ==='; df -h; echo '=== inodes ==='; df -i
echo '=== home ==='; sudo du -sh /home/ubuntu/* 2>/dev/null | sort -rh | head -20
echo '=== runners ==='; for r in /home/ubuntu/actions-runner-*; do echo "-- $r"; sudo du -sh "$r"/_work "$r"/_diag "$r"/_temp 2>/dev/null; done
echo '=== var ==='; sudo du -sh /var/log /var/cache /var/lib/docker 2>/dev/null
echo '=== cache ==='; sudo du -sh /home/ubuntu/.cache 2>/dev/null; sudo du -sh /home/ubuntu/.cache/ms-playwright 2>/dev/null
docker system df 2>/dev/null || echo 'no docker'
```

## Step 2 — clean ONLY regenerable weight (after seeing Step 1 numbers)
Never touch: /data/2k, /var/www, any runner's config.sh/.credentials/.env,
the only copy of any repo or model file.
```bash
sudo journalctl --vacuum-time=3d                      # proved safe 2026-12-05, freed ~1.1 GB then
sudo apt-get clean                                     # package cache
for r in /home/ubuntu/actions-runner-*; do
  sudo find "$r/_temp" -mindepth 1 -delete 2>/dev/null # per-run temp, always regenerable
  sudo find "$r/_diag" -name '*.log' -mtime +7 -delete 2>/dev/null  # old runner diag logs only
done
rm -rf ~/.cache/ms-playwright ~/.npm/_cacache 2>/dev/null   # re-downloaded by the e2e job itself
df -h                                                  # verify the free space actually moved
```
Stale _work checkouts: list them first (`ls -lt <runner>/_work`), delete only
checkouts for runs that already finished, keeping the newest per repo.

## Step 3 — re-run and watch
GitHub connector has NO rerun/dispatch tool. Use the signed-in browser:
Actions tab → failed CI run → "Re-run failed jobs"; same for deploy
(or open deploy.yml → "Run workflow" on main @ b7a2c23).
A connector push to main would also retrigger both (push triggers), but a
browser rerun is cleaner. Watch both to a conclusion and record run numbers.
