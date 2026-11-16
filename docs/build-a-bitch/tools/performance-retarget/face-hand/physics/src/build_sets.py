#!/usr/bin/env python3
"""build_sets.py — build physics vertex sets from the posed-rig harness itself.

Selects verts by dominant skin bone (weight >= 0.5) using the live skeleton,
so the sets are guaranteed to be in the same (mesh, vert) index space the
probe uses. Merges into the base probe sets (tongue/teeth/lips).

Sets added:
  chin        : verts dominated by the chin bone (contact-seating target)
  belowJaw    : verts dominated by belowJaw (jaw underside flesh)
  palmHand    : DEF-handR + proximal finger segment verts (the palm surface)
  fingerTip   : DEF-f_index03R verts (the hooking fingertip)
  cheekR/cheekL : cheekUpper+cheekLower verts per side (flesh-drag patch)

Usage: python3 build_sets.py <www_dir> <base_sets.json> <out.json>
"""
import http.server, json, os, socketserver, sys, threading

SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8995

JS = """
() => {
  const meshes = [];
  scene.traverse(o => { if (o.isSkinnedMesh) meshes.push(o); });
  const WANT = {
    chin: ['chin'],
    belowJaw: ['belowJaw'],
    palmHand: ['DEF-handR','DEF-f_index01R','DEF-f_middle01R','DEF-f_ring01R','DEF-f_pinky01R','DEF-thumb01R'],
    fingerTip: ['DEF-f_index03R'],
    cheekR: ['cheekUpperR','cheekLowerR'],
    cheekL: ['cheekUpperL','cheekLowerL'],
    lipLowMid: ['lipLowerMiddle'],
    lipUpMid: ['lipUpperMiddle'],
  };
  const out = {};
  for (const k in WANT) out[k] = {};
  meshes.forEach((m, mi) => {
    const pos = m.geometry.attributes.position, si = m.geometry.attributes.skinIndex,
          sw = m.geometry.attributes.skinWeight, bones = m.skeleton.bones;
    const names = bones.map(b => (b.name || '').replace(/\\./g, ''));
    for (let i = 0; i < pos.count; i++) {
      let best = -1, bw = 0;
      for (let k = 0; k < 4; k++) { const w = sw.array[i*4+k]; if (w > bw) { bw = w; best = si.array[i*4+k]; } }
      if (bw < 0.5 || best < 0) continue;
      const bn = names[best];
      for (const set in WANT) if (WANT[set].includes(bn)) { (out[set][mi] = out[set][mi] || []).push(i); }
    }
  });
  return out;
}
"""


def serve(www):
    os.chdir(www)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), Quiet)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    from playwright.sync_api import sync_playwright
    www, base_p, out_p = sys.argv[1:4]
    serve(os.path.abspath(www))
    with sync_playwright() as p:
        new = None
        for attempt in range(5):  # shared-VM OOM kills the renderer under load; retry
            try:
                b = p.chromium.launch(executable_path=SHELL, headless=True,
                                      args=['--no-sandbox', '--disable-dev-shm-usage',
                                            '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                pg = b.new_page(viewport={'width': 270, 'height': 480})
                pg.set_default_timeout(90000)
                pg.goto(f'http://127.0.0.1:{PORT}/index.html')
                pg.wait_for_function('window.__ready===true', timeout=600000)
                new = pg.evaluate(JS)
                b.close()
                break
            except Exception as e:
                print('build_sets attempt', attempt, 'failed:', str(e)[:100], flush=True)
                try:
                    b.close()
                except Exception:
                    pass
        if new is None:
            raise RuntimeError('build_sets: harness never became ready')
    sets = json.load(open(base_p))
    for k, v in new.items():
        sets[k] = {str(mi): verts for mi, verts in v.items()}
        print(k, {mi: len(verts) for mi, verts in v.items()})
    os.makedirs(os.path.dirname(os.path.abspath(out_p)), exist_ok=True)
    json.dump(sets, open(out_p, 'w'))
    print('wrote', out_p)


if __name__ == '__main__':
    main()
