---
sidebar_position: 1
title: "Running the examples"
---
# Running the examples

## Build DES

From the DES source folder:

```bash
make ndims=2      # dynearthsol2d
make ndims=3      # dynearthsol3d
```

Use the revision in the example's *Build* row. Most downloads target
[DynEarthSol master](https://github.com/GeoFLAC/DynEarthSol) and give
each pore-fluid property as one number, for example `fluid_rho0 = 1000`.
Examples that specify `3774df0` retain the input format of that revision,
including brackets around the fluid properties. Use the matching executable
for every stage of an example.

Put the executables on your `PATH`, or call them with their full path.
For the Python reader and ParaView converter, set the source-folder path:

```bash
export DES_SOURCE=/path/to/DynEarthSol
export PYTHONPATH="$DES_SOURCE${PYTHONPATH:+:$PYTHONPATH}"
```

## Run an example

Each example's files come in one zip, linked in its *At a glance* box: `input.cfg`,
and any mesh (`.poly`) or restart frame (`.save.NNNNNN.vtkhdf` and `.info`) it starts from.
Unpack it somewhere writable and run the commands given in the
example's "Input and how to run" section, for instance

```bash
mkdir -p ~/runs && cd ~/runs
unzip theis.zip
cd theis
export OMP_NUM_THREADS=1
dynearthsol3d input.cfg
```

`dynearthsol2d -h` lists every input option with its default and meaning.
Each page lists the settings that define its example.

## Look at the output

DES names its output after `sim.modelname`: `<model>.info` lists the saved
frames (frame, step, time in seconds), and `<model>.save.NNNNNN.vtkhdf`
holds the fields of each frame together with its restart checkpoint.
`sim.output_step_interval` and `sim.output_time_interval_in_yr` control the
saved-frame cadence.

```python
import sys; sys.path.append('/path/to/DynEarthSol')
from Dynearthsol import Dynearthsol
model = Dynearthsol('theis')
p = model.read_field(model.frames[-1], 'pore pressure')
```

`python3 "$DES_SOURCE/2vtk.py" <model>` converts the frames for ParaView; add `-g` for a
run that restarted from another, to include the frames before the restart.

## Reproduce a figure

Each page names the script that ran the whole study behind its figure (all
meshes and time steps). The scripts are in `benchmarks/poromechanics/` and
`tests/functional/hydromechanics/`. The example's *At a glance* box and
bundled README link to the recorded study's source and runners. Run the
study script from that checkout to generate the inputs used for the figure.
The downloadable records preserve the hashes of the original study files.
An updated example input can have a different hash because it uses the
current fluid syntax or the current relation between the Biot coefficient
and the grain modulus. The bundled record links to the archived figure inputs.
The version manifest records the regression comparisons used to check the
integrated source.
