"""Road data for Hunt Scout's CarPlay directions. Builds one part of the country and packs it for hosting.
   python build.py <extract.osm.pbf> <run name> <out folder>
Makes <run>-0.bin, <run>-1.bin ... (gzipped squares end to end) and <run>.json: where each square sits, and the cells covered.
Run by .github/workflows/build.yml. Roads: OpenStreetMap contributors (ODbL), extract by Geofabrik. Engine: Valhalla."""
import gzip, json, os, pathlib, subprocess, sys, time
from valhalla.config import get_config

pbf, run, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
tiles = pathlib.Path('tiles'); tiles.mkdir(exist_ok=True); out.mkdir(parents=True, exist_ok=True)
cfg = get_config(tile_extract='', tile_dir=str(tiles))
cfg['mjolnir'].update(tile_extract='', include_bicycle=False, include_pedestrian=False, concurrency=os.cpu_count())  # driving only: smaller files
conf = pathlib.Path('valhalla.json'); conf.write_text(json.dumps(cfg))
t = time.time()
r = subprocess.run([sys.executable, '-m', 'valhalla', 'valhalla_build_tiles', '-c', str(conf), pbf], capture_output=True, text=True)
if r.returncode: print(r.stdout[-3000:], r.stderr[-3000:]); sys.exit(1)
print('BUILD minutes %.1f' % ((time.time() - t) / 60))
where, cells, n, f, size = {}, set(), 0, None, 0
for g in sorted(tiles.rglob('*.gph')):
    name = str(g.relative_to(tiles)); b = gzip.compress(g.read_bytes(), 9, mtime=0)
    if f is None or size + len(b) > 1_500_000_000:
        if f: f.close(); n += 1
        f = open(out / f'{run}-{n}.bin', 'wb'); size = 0
    where[name[:-4]] = [n, size, len(b)]; f.write(b); size += len(b)
    p = name[:-4].split('/')
    if p[0] == '2':
        i = int(''.join(p[1:])); cells.add((i // 1440 // 4 - 90, i % 1440 // 4 - 180))
f.close()
(out / f'{run}.json').write_text(json.dumps({'run': run, 'cells': sorted(cells), 'where': where}, separators=(',', ':')))
print('SQUARES', len(where), 'MB %.0f' % (sum(x[2] for x in where.values()) / 1e6), 'CELLS', len(cells), 'FILES', n + 1)
import valhalla
act = valhalla.Actor(cfg)  # a few drives between public places, so a bad build is seen before it is used
for name, a, b in json.loads(pathlib.Path(__file__).with_name('drives.json').read_text()).get(run.rstrip('0123456789'), []):
    try:
        d = act.route({'locations': [{'lat': a[0], 'lon': a[1]}, {'lat': b[0], 'lon': b[1]}], 'costing': 'auto', 'units': 'miles', 'costing_options': {'auto': {'use_tracks': 0.5}}})
        d = json.loads(d) if isinstance(d, str) else d; s = d['trip']['summary']
        print('DRIVE', name, '%.1f mi %.0f min' % (s['length'], s['time'] / 60))
    except Exception as e: print('DRIVE', name, 'FAILED', e)
