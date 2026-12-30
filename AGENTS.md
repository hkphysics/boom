# Project guidelines

## References

- When citing a reference please do a web search to make sure that the
  reference exists the context is accurate
  
- For information about this code please look at the github
  hkphysics/boom and in particular look at the wiki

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