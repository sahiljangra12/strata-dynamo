# Known limitations

Not built, and shown as "not connected yet" on the site:

- Sea ice extent, sea level, ocean heat, glaciers, extreme heat, drought, river discharge, reservoirs, water stress and forest loss as numbers. Their hosts could not be reached from the build environment, or they need a key.
- NOAA, Hadley Centre and Berkeley Earth temperature records, so the multi-dataset comparison is still a plan.
- Air monitors outside the Baltimore area.
- Neighborhood data for any city but Baltimore.
- Installed capacity, electricity access and data-center demand.
- Emissions by economic sector.

Built more simply than the brief:

- Dark theme only. No light mode.
- Map Studio reads GeoJSON, KML and CSV. No GeoTIFF, vector tiles or per-class styling. Files are drawn as outlines and points.
- Downloads are CSV, JSON, GeoJSON and one binary grid. No Parquet, NetCDF or GeoTIFF.
- Chart Studio has no box plots, calendar charts, heatmaps or layout presets, and no PDF export.
- Clouds are not drawn on the lit globe. The daily true-color layer shows real ones.
- The logo has no animation. Social drafts for NaadForge and automatic literature discovery are not built.
- Study intervals leave out some sources of error. Each study page lists them.
- No review by an outside scientist, and no outside accessibility audit.
