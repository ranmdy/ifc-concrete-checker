# Errors and fixes

Running log of everything that broke while building this. Newest at the bottom.

## 2026-12-09

**uv install hung for 5+ minutes.** `uv pip install ifcopenshell pyyaml numpy` sat there with no output. `ps` showed three other uv installs running at the same time (torch, open3d, ultralytics for my other projects), all pointing at the same default uv cache. Looked like they were queueing on the cache lock and all fighting over a slow connection (PyPI's simple index took 11 s to return, about 12 KB/s). Killed my install and re-ran it with its own cache dir (`UV_CACHE_DIR=...`) so it didn't wait on the others. Still slow because of the bandwidth, but it was moving.

**`timeout: command not found`.** Tried to wrap the install in `timeout 280`, which is GNU coreutils, not on macOS by default. Dropped it.

**Sample IFC files came down as 130 byte files.** Listing the buildingsmart-community/Community-Sample-Test-Files repo through the GitHub API gave sizes of ~130 bytes for every model. Those are Git LFS pointer files, not the models. Raw links give you the pointer too. Fixed by downloading from `media.githubusercontent.com/media/...` instead, which resolves LFS. Clinic_Structural.ifc came out at 19 MB which is about right.
