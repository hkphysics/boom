# boom
An open-source code for 1D hydrodynamics and neutrino transfer by Itamar Lichtenstadt, with additions by Joseph Chen-Yu Wang.

## Physics
See **Docs**: Thesis by J. C. Wang.

## Code Description
Very little is given in the HTML files in **Docs**.

## Running the Code
See **READMEseb.md**.

## History

* The foundations of the code were written by Itamar Lichtenstadt in the 1980s and 1990s and were used to author the following papers:

  * Lichtenstadt, I., Sack, N., & Bludman, S. A. (1980). "Effects of thermal stiffness on stellar collapse." *The Astrophysical Journal*, 237, 903. (Uses 1D Lagrangian hydrodynamics to model adiabatic collapse and shock-heating explosions.)

  * Lichtenstadt, I., & Bludman, S. A. (1984). "Neutrino transport and shock propagation in stellar collapse." *The Astrophysical Journal*, 276, 746. (Integrates neutrino transport directly into the 1D collapse hydro code.)

  * Myra, E. S., Bludman, S. A., Hoffman, Y., Mathieu, N., Lichtenstadt, I., Sack, N., & Van Riper, K. A. (1987). "General relativistic core collapse with a soft nuclear equation of state." *The Astrophysical Journal*, 318, 744.

* For his 1998 dissertation under his advisor Craig Wheeler, Joseph C. Wang added three parts:

  * Hydrodynamic mixing code
  * Mu and tau neutrino interactions
  * Lagrangian rescaling code

In releasing the code, Dr. Wang changed the name from `collapse` to `boom`.

## To Do / Current Work

The main issue with `boom` is that it assumes all matter is in 
nuclear statistical equilibrium, which makes the code unsuitable once 
the shock exits the iron core and reaches the silicon shell. Dr. Wang is 
currently working on applying AI to physics and is experimenting 
with AI agents for scientific code development.  
