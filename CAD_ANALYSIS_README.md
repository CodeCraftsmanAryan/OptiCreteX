# OptiCreteX CAD Drawing Analysis

## Supported input
- DXF (`.dxf`) 2D drawing files. Native DWG is not parsed directly; export DWG to DXF in AutoCAD first.

## Install / run
1. Activate the backend virtual environment.
2. Run `pip install -r requirements.txt` from `backend`. This installs `ezdxf` for DXF parsing.
3. Start Flask as usual from `backend` (`python app.py`).
4. Start the frontend (`npm install` once, then `npm run dev`).
5. In OptiCreteX, open **CAD drawing analysis**, choose a DXF file, set its drawing units and the assumed concrete thickness, then analyze.

## What it reports
- Entity counts, layer names/counts, extracted text annotations and drawing extents.
- Possible plan area from closed polylines; estimated concrete volume = detected closed-polyline area × user-entered thickness.
- Approximate material quantities based on the existing reference recipe in the app, and ML-predicted compressive strength for that reference recipe at the chosen age.

## Important limitations
This is a preliminary takeoff, not a structural-design engine. Closed polylines may include overlapping/nested boundaries, openings or unrelated geometry. Bulged polyline segments are approximated as straight segments for area. The feature does not derive reinforcement schedules, loads, foundation/beam/column quantities, code compliance or structural capacity. Quantities and strength must be checked by a qualified structural engineer and validated by a concrete laboratory before construction.
