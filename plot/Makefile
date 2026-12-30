.SUFFIXES: .srs

COMDECKS=../hcol/comdecks

bin=../bin

include ../Makefile.opts
LIBS=-L../lib -lboom

# The plot tools (plotr, plframe, plsnaps, plotenu, plshockr, plotro,
# plotro2) were ported to Python in pyplot/ and their Fortran sources were
# removed.  Only plrates remains (it calls the Fortran EOS library directly
# and has no Python port).

all: plrates

plrates: plrates.o
	$(FC) plrates.o $(LDFLAGS) $(LIBS) $(SYSLIBS) -o plrates

clean:
	rm -f *.o *~ plrates *.out \#* in out

# here was a buggy dependence which produced $(FC) -F (obsolete) option
#.srs.F:
#	$(bin)/prefort n ../hcol/comdecks $*.srs
#	mv $*.f $*.F

.srs.o:
	$(bin)/prefort n $(COMDECKS) $*.srs 
	mv $*.f $*.F 
	$(FC) -c $(FFLAGS) $*.F -o $*.o
	rm $*.F
