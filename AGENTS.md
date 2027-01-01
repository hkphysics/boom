# Project guidelines

## Internal
- Do not modify the files in prefort or the file eoswesty.srs.  This
  is third party code that should match upstream.

## References

- When citing a reference please do a web search to make sure that the
  reference exists the context is accurate
  
- For information about this code please look at the github
  hkphysics/boom and in particular look at the wiki

## Plotting data integrity

- **NEVER modify the data and NEVER do data smoothing when plotting.**
  The curves plotted must be exactly the values stored in the output files
  (e.g. `outputs/*.t12`, `*.t15`). Do not filter, despike, bin, average,
  interpolate, or otherwise transform the plotted values.
- If the raw data contain artifacts, spikes, or other strange behavior,
  **note this explicitly** (in the plot annotation, the caption, and/or the
  commit/issue) but still plot the unmodified data. Do not silently clean
  it up -- the artifacts are part of the honest result and often point to a
  real diagnostic issue (see e.g. hkphysics/boom issue #1).
- When a feature looks suspicious, investigate and report it rather than
  editing the numbers to make the figure look cleaner.

## Fortran style

- use the same capitalizatio style as the original file
- make sure all lines are within 80 characters
- when modifying a file look for ways of using more modern Fortran
  and removing old idioms
- When modifying a loop, convert it to modern `do ... end do`
  syntax. Do not introduce or preserve old-style labeled loops (`do 10
  i=1,n` ... `10 continue`).
- Prefer Fortran-90 style array instructions (array syntax,
  e.g. `c(:,:) = a(:,:) + b(:,:)`) as much as possible instead of
  element-by-element loops.