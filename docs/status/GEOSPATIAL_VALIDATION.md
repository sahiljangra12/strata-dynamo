# Geospatial validation

- Grid: 90 x 180 cells, orientation, cell centers, scale factor and fill value checked at every refresh. Cell values compared one by one with the source for 1900, 1951, 1998 and the latest year: no differences beyond 0.1 °C rounding.
- Area: an octant of the sphere, and two polygons against d3-geo, agree within one part in a million. Date line handled. Rings around a pole are refused.
- Distance: quarter meridian and a date-line crossing.
- Areas use a sphere, which differs from the ellipsoid by up to about 0.5%.
- Outlines are simplified for display and never used for calculation, except zone adjacency in SD-002, which uses the tract outlines simplified by about 4 m.
