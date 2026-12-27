# Project guidelines

## Fortran style

- When modifying a loop, convert it to modern `do ... end do` syntax. Do not introduce or preserve old-style labeled loops (`do 10 i=1,n` ... `10 continue`).
- When making modifications, use Fortran-90 style array instructions (array syntax, e.g. `c(:,:) = a(:,:) + b(:,:)`) as much as possible instead of element-by-element loops.