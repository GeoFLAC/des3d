DES3D tutorial: foliated rock, a plane of weakness in slate
===========================================================

Manual page: https://geoflac.github.io/DynEarthSol/docs/tutorial/slate-cleavage

slate-cleavage.cfg   a block of slate shortened from one side, with its
                     cleavage as a plane of weakness (mat.weak_plane_mattypes),
                     dipping 30 degrees toward the pushing wall
slate_figures.py     plastic strain with the cleavage, plastic strain rate and
                     the compression against shortening of each run, and the
                     numbers below

From a DynEarthSol checkout built with "make ndims=2", extract this bundle
into a new directory inside the checkout, then copy the cfg into one folder
per run, change mat.ti_axis as the page says, and run in each folder (3 to
8 minutes on 2 threads):

    OMP_NUM_THREADS=2 ../../dynearthsol2d slate.cfg
    python3 ../slate_figures.py none horizontal dip30 dip60

Checked with DynEarthSol 9b1a192 (branch feature/weak-plane, 2027-01-01), at
50 kyr (500 m of shortening):
no cleavage                  compression 181 MPa
horizontal cleavage          compression 137 MPa; cleavage turned 52 deg in the bands
cleavage dipping 30 toward   compression 114 MPa; cleavage turned 12 deg in the bands
cleavage dipping 60 toward   compression 168 MPa; cleavage turned 16 deg in the bands
