# hunt-scout-roads

Open road data for driving directions in Hunt Scout by Ollem. The app works out directions on the phone, so they keep working
without a cell signal.

- **Where the roads come from:** © OpenStreetMap contributors. The data here is made from OpenStreetMap and is available under the
  same [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/). See
  [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright).
- **How it is made:** `build.py` turns a [Geofabrik](https://download.geofabrik.de/north-america/us.html) extract into
  [Valhalla](https://github.com/valhalla/valhalla) road squares, for driving only. `.github/workflows/build.yml` runs it, one part of
  the country at a time, and puts the result under Releases.
- **now.json** lists the sets the app uses. Each set only fits together with itself.
- In a release, `<set>.json` says where each square sits inside the `.bin` files: file number, start and length. Each square is gzipped.

Roads on this map may be closed, gated, private or impassable. Check with the land manager before you go.
