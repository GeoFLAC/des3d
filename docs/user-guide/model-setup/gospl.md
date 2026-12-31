---
sidebar_position: 9
slug: /user-guide/gospl
title: Coupling with GoSPL
description: Build DynEarthSol with GoSPL, configure and run a coupled tectonics and landscape-evolution model, and read its output
---

import useBaseUrl from '@docusaurus/useBaseUrl';

# Coupling with GoSPL

[GoSPL](https://github.com/Geodels/gospl) is a landscape-evolution model:
river incision, sediment transport, hillslope diffusion and marine
deposition. Coupled with it, DES sends its surface velocities to GoSPL, and
GoSPL returns the change of elevation from erosion and deposition. This page
covers the build, the coupling, its options, running and output;
[the GoSPL tutorial](../../tutorial/advanced/couplinggospl.md) works through
an example.

## Installation


You need:

- ✅ GoSPL 2026.6.30 or later installed through conda (earlier releases do not
  read the letter boundary codes used below)
- ✅ `gospl_extensions`
- ✅ DynEarthSol compiled in 3D with GoSPL support (`ndims=3
  usegospl=1`; the source tree must include the `gospl_driver`
  directory), which needs the toolchain of
  [Installation](../../getting-started/installation.md); see
  [below](#build-dynearthsol-with-gospl-support)

:::tip Skip the setup with Docker
Everything from here through [Build DynEarthSol with GoSPL
support](#build-dynearthsol-with-gospl-support) can be skipped with one
Docker image — see [Running with Docker](#running-with-docker) at the end of
this page.
:::

### Install GoSPL
Refer to https://gospl.readthedocs.io/en/latest/getting_started/installConda.html.

**Already have conda, from whatever distribution?** Create the `gospl`
environment directly — the rest of this page assumes an environment
named `gospl`, activated with `conda activate gospl`, whichever track you
took to get here:

```bash
# or `conda create` if you don't have mamba
mamba create -y -n gospl -c geodels -c conda-forge gospl python=3.11
```

**Need conda first?** The quickest way to get one is Miniforge:

```bash
curl -fsSL "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-$(uname -m).sh" -o /tmp/miniforge.sh
bash /tmp/miniforge.sh -b -p $HOME/miniforge3
rm /tmp/miniforge.sh
$HOME/miniforge3/bin/mamba create -y -n gospl -c geodels -c conda-forge gospl python=3.11
$HOME/miniforge3/bin/conda clean -afy
```

If your conda lives somewhere other than `$HOME/miniforge3`, remember to
update `CONDA_ENV_PATH` when [building DynEarthSol with GoSPL
support](#build-dynearthsol-with-gospl-support) below.

:::tip If conda stalls on "retrying with next repodata source"
That means it's using the slow classic dependency solver. Add
`--solver=libmamba` to the `conda create` command above (conda 23.10 or
later), or set it once with `conda config --set solver libmamba`. With
mamba 2, `mamba activate` needs a one-time
`mamba shell init --shell bash` (or `zsh`) and a new shell before it works.
:::

### Install gospl_extensions

GoSPL is written in Python and DynEarthSol in C++. `gospl_extensions` is the
bridge between them. It provides:

- a **C++ entry point**: `libgospl_extensions.so` and a header, so DynEarthSol
  can drive a Python model from compiled code;
- **`EnhancedModel`**: a GoSPL subclass that can be stepped externally, take
  imposed velocities and hand back an elevation change;
- **interpolation** between the DES mesh and the GoSPL mesh, which are built
  independently and at different resolutions.

```bash
git clone https://github.com/GeoFLAC/gospl_extensions.git
cd gospl_extensions/cpp_interface
conda activate gospl
command -v python3        # must print $CONDA_PREFIX/bin/python3
make install-local                                                     # Linux
make install-local PYTHON_LIBS="$CONDA_PREFIX/lib/libpython3.11.dylib" # macOS
```
The build takes its Python headers from the first `python3` on `PATH`. If
that's some other Python (Homebrew's, say), it builds against the wrong
headers with no warning — the `command -v` check above catches that before
it happens; put `$CONDA_PREFIX/bin` first on `PATH` if it doesn't point into
the `gospl` environment.

:::tip Check your build
You will see this message if successful:
```
Installing locally for DynEarthSol integration...
✅ Installed locally to gospl_extensions/lib and gospl_extensions/include
```
:::

### Build DynEarthSol with GoSPL support

The build itself just needs `usegospl=1` (plus `ndims=3`,
below) — set the two paths first, if yours aren't at their defaults, so the
build command stays copy-pasteable either way:

1. `GOSPL_EXT_DIR` defaults to `$(HOME)/opt/gospl_extensions`. If
   `gospl_extensions` isn't there, `export` the real path once, in the same
   shell you'll build and run in:
   ```bash
   export GOSPL_EXT_DIR=/path/to/gospl_extensions
   ```
2. `CONDA_ENV_PATH` defaults to `$(HOME)/miniforge3/envs/gospl`, where the
   Miniforge install above puts it. If your `gospl` environment is
   elsewhere, `export` it the same way — or, simplest, with the environment
   active, point it at itself: `export CONDA_ENV_PATH=$CONDA_PREFIX` works
   wherever that environment actually lives, Miniforge or otherwise:
   ```bash
   export CONDA_ENV_PATH=/path/to/envs/gospl
   ```
   Either variable can also be edited directly in the Makefile instead —
   but exporting means the build command below never needs editing, whether
   your paths are the defaults or not: `make` reads an exported variable the
   same way it reads one passed on its own command line.
3. Check both paths before building, whether you exported them or are
   relying on the defaults (the `:-` fallback below matches the Makefile's
   own default, so this works either way):
   ```bash
   ls "${GOSPL_EXT_DIR:-$HOME/opt/gospl_extensions}"
   ls "${CONDA_ENV_PATH:-$HOME/miniforge3/envs/gospl}"
   ```
   The first should list `include` and `lib` (from `make install-local` in
   [Install gospl_extensions](#install-gospl_extensions)); the second should
   look like a Python environment (`bin/python3`, `lib/python3.11`, …). An
   empty or missing directory here means a wrong path now, not a build
   error later.
4. Build with any conda environment active or none; it doesn't matter unless
   that environment has its own compilers ahead of the system ones.
   `make config` prints what was actually picked up:
   ```bash
   make clean
   make -j4 usegospl=1 ndims=3
   ```
   `ndims=3` is **required** for the GoSPL coupling. MMG, which its
   remeshing needs, is part of every build. See
   [Adaptive mesh refinement with MMG](../numerical-controls/mmg.md) and
   [Known limitations](#known-limitations) below.

:::tip macOS
No extra steps needed: the paths to `libgospl_extensions.so` and `libpython`
are written into the executable at build time, so nothing like
`DYLD_LIBRARY_PATH` is required to run it afterward. The one thing to get
right is OpenMP: with `usegospl=1`, the build must link the `gospl`
environment's own `libomp`, not Homebrew's — `CONDA_ENV_PATH` (step 2 above)
is what selects it. GoSPL's Python loads the environment's copy into the
same process, and if the executable brought in a second, different `libomp`,
the run aborts immediately with `OMP: Error #15: ... libomp.dylib already
initialized`.
:::

:::tip This builds whatever commit is checked out, not a specific release
A plain clone's `master` branch is typically ahead of the latest tagged release (e.g.
`v2.0.2`), not that release itself. For a specific, reproducible version, check out
its tag before building: `git checkout v2.0.2`. The running binary's own startup
output names exactly what it was built from, e.g.
`[build][code] rev=v2.0.2-136-gc96c00e, branch=master, ...` means 136 commits past
`v2.0.2`; see [Provenance](../running/diagnostics.md#provenance).
:::

:::tip Check your build
When the build is successful, you should see the following message:
```
==============================================
✅ DynEarthSol built with GoSPL support!
==============================================
🚀 To run with GoSPL support:

Use the wrapper script (PYTHONPATH is set automatically):
  ./dynearthsol-gospl your_input.cfg

Or set PYTHONPATH manually and use the regular executable:
  PYTHONPATH=/home/auser/opt/gospl_extensions/cpp_interface:$PYTHONPATH ./dynearthsol3d your_input.cfg
==============================================
```
:::

### Verify the build

Run these four checks before moving on:

```bash
./dynearthsol3d --help | grep gospl                # options registered?
conda activate gospl && python -c "import gospl"   # GoSPL importable?
ldd dynearthsol3d | grep python                    # linked to Python? (macOS: otool -L dynearthsol3d | grep -i python)
cat dynearthsol-gospl                              # wrapper script written?
```

## Running with Docker


An alternative to the manual setup above
([Install GoSPL](#install-gospl) through
[Build DynEarthSol with GoSPL support](#build-dynearthsol-with-gospl-support)):
`GOSPL=1 ./build.sh` in the DynEarthSol repository root builds the image
`dynearthsol/gcc-11-gospl`. It has the `gospl` conda environment (activated in
every login shell), `gospl_extensions` and a 3D `dynearthsol3d` already
inside, so none of the host setup is needed. Mount a directory for your case
and run from it:

```bash
docker run --rm -it -v /path/to/case:/home/human/case dynearthsol/gcc-11-gospl bash
cd ~/case
cp ~/DynEarthSol/gospl_driver/examples/* .
~/DynEarthSol/dynearthsol-gospl ./gaussian-weakzone-3d-with-gospl.cfg
```

The `cp` above seeds the mounted directory with the bundled example — copy in
your own `.cfg` and GoSPL YAML instead once you have one.

:::tip This builds whatever commit is checked out, not a specific release
The Dockerfile copies your local working tree as-is; it doesn't pin or fetch a
specific DynEarthSol version. A plain clone's `master` branch is typically ahead
of the latest tagged release (e.g. `v2.0.2`), not that release itself. For a
specific, reproducible version, check out its tag on the host before running
`./build.sh`: `git checkout v2.0.2`. The running binary's own startup output
names exactly what it was built from, e.g.
`[build][code] rev=v2.0.2-136-gc96c00e, branch=master, ...` means 136 commits
past `v2.0.2`; see [Provenance](../running/diagnostics.md#provenance).
:::

### WSL troubleshooting

If `./build.sh` fails with `docker: command not found`, install Docker
Desktop on Windows, then enable it for WSL: Settings → Resources → WSL
Integration → check "Enable integration with my default WSL distro".

If instead you see

```
ERROR: permission denied while trying to connect to the Docker daemon socket at unix:///var/run/docker.sock
```

add yourself to the `docker` group:

```bash
sudo usermod -aG docker $USER
```

then restart a new shell to take effect. When starting a plain new shell in
the same session isn't enough, you need to restart wsl (`wsl --shutdown` from
Windows, then reopen the terminal).

## How coupling works


One coupling event, between the previous event at $t_\mathrm{prev}$ and the
current one at $t_\mathrm{now}$ (`gospl_coupling_frequency` DES steps apart in
`steps` mode):

![DES3D–goSPL coupling loop](../../tutorial/img/gospl/coupling-loop.svg)

DES3D and GoSPL exchange data in a way inspired by the [**ASPECT-FastScape simple
coupling scheme**](https://onlinelibrary.wiley.com/doi/10.1029/2021TC007166):

1. **DES → GoSPL:** At each coupling event, DES passes time-averaged
   surface velocities to GoSPL. The velocity is $\overline{v} = \Delta
   \mathrm{coord} / \Delta t$, where $\Delta\mathrm{coord}$ is the
   displacement of each surface node since the *previous* coupling event and
   $\Delta t$ is the model time elapsed since then. Time-averaging filters
   out quasi-dynamic inertial oscillations that would otherwise perturb
   GoSPL's drainage network. The first coupling event, and the first one
   after any remesh, has no valid previous displacement to average over, so
   it uses the instantaneous velocity instead.
   ![Time-averaged surface velocity](../../tutorial/img/gospl/velocity-averaging.svg)
2. **GoSPL → DES:** GoSPL advances by $\Delta t$: it applies the
   velocities (horizontal advection and vertical uplift), river incision and
   hillslope diffusion, and returns an elevation change $\Delta h$ at
   every surface node.
3. **Tectonic uplift accounting:** $\Delta h$ contains *only* the erosion
   and diffusion component. GoSPL subtracts the uplift
   ($v_z \Delta t$) before returning it, because DES already applied the
   same displacement through its Lagrangian mechanical solver; returning
   the full change would count the tectonic uplift twice. DES adds
   $\Delta h$ to the z-coordinates of its surface nodes. Note that
   $\Delta h$ is not $\Delta\mathrm{coord}_z$: $\Delta\mathrm{coord}_z$
   is DES's tectonic displacement, while $\Delta h$ is the surface-process
   change added on top of it. ![Uplift removal: Δh is erosion and diffusion only](../../tutorial/img/gospl/uplift-removal.svg)
   Erosion removes the markers above the new surface, and a deposit gets
   markers of `mat.mattype_sediment` (default 0), so set it when the model
   has more than one material. The time step also counts this surface
   change, averaged over the coupling interval.
4. **Persistent drainage state:** GoSPL's river network state is
   preserved across DES remeshing events so that drainage divides are
   not reset after mesh adaptation.
5. **Padded GoSPL mesh:** The GoSPL mesh extends beyond the DES domain
   by a configurable padding fraction (`gospl_mesh_padding`, default
   0.1) to avoid edge artifacts during extension. ![Padded, perturbed goSPL mesh](../../tutorial/img/gospl/gospl-mesh-padding.svg)

### What crosses the interface

| Direction | What is passed | Driver call |
|-----------|----------------|-------------|
| DES → GoSPL, once | Initial surface elevation, seeding GoSPL's `hGlobal` | `apply_elevation_data()` |
| DES → GoSPL, each event | Time-averaged surface velocity (vx, vy, vz) | `set_surface_velocity()` |
| GoSPL → DES, each event | Elevation change from erosion and diffusion only | `run_and_get_erosion()` |
| GoSPL → DES, on demand | Current elevation at any query point | `interpolate_elevation_to_points()` |

You never call these directly, but knowing the names makes the log output
readable.

### Coupling modes

| `gospl_coupling_mode` | Trigger parameter | Meaning |
|-----------------------|-------------------|---------|
| `steps` (default) | `gospl_coupling_frequency` | GoSPL runs every N DES steps |
| `time` | `gospl_coupling_interval_in_yr` | GoSPL runs every T model years |

![Coupling modes: steps vs time](../../tutorial/img/gospl/coupling-modes.svg)

### Known limitations

- **The coupling interval is a trigger, not a clamp.** In `time` mode,
  `gospl_coupling_interval_in_yr` only decides *when* coupling fires. The
  `dt` handed to GoSPL is the time accumulated since the last event, so if
  DES's adaptive time step exceeds the interval, coupling fires every DES
  step and GoSPL's step silently becomes DES's `dt`. There is no
  sub-stepping or truncation back to the nominal interval.
- **Remeshing between coupling events.** The coupling clock is unaffected
  by remeshing: coupling occurs at the set schedule whether remeshing occurs
  during a coupled interval or not. GoSPL's elevation state is not re-seeded
  from DES afterwards, i.e. GoSPL owns the topography. Remeshing renumbers
  the nodes, so the coupling event right after any remesh uses the
  instantaneous velocity instead of the time-averaged one, even if the
  remesh happened to leave the surface node count unchanged, where comparing
  node counts alone would otherwise miss the renumbering and difference
  unrelated nodes. The log line names the case: `GoSPL: instantaneous
  velocity at t=... yr: remeshed since the last coupling (surface nodes
  N0 -> N1[, same count])`.
- **The GoSPL mesh is fixed at startup.** It is generated once, sized to the
  DES model's *initial* top surface plus `gospl_mesh_padding` on each side,
  and never regenerated (on restart an existing mesh file is reused as is).
  The padding fraction therefore bounds how much lateral extension the DES
  model can accumulate before its surface approaches the GoSPL mesh
  boundary, where edge artifacts can reappear. Nothing warns you when this
  happens, so choose a generous `gospl_mesh_padding` for strongly extensional
  models.

## Configuration

### DES options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `surface_process_option` | 0 | Set to **11** to enable GoSPL |
| `surface_process_gospl_config_file` | (empty) | Path to your GoSPL YAML file |
| `gospl_coupling_mode` | `steps` | `steps` or `time` — controls what the coupling interval means |
| `gospl_coupling_frequency` | 1 | GoSPL runs every N DES steps (used when `gospl_coupling_mode = steps`) |
| `gospl_coupling_interval_in_yr` | 1000 | GoSPL runs every T model years (used when `gospl_coupling_mode = time`) |
| `gospl_velocity_coupling` | `true` | Pass surface velocities to GoSPL for smoother drainage-network evolution |
| `gospl_mesh_resolution` | -1 | GoSPL grid spacing in meters (-1 = automatic: nx = ny = floor(√n_top) + 1) |
| `gospl_mesh_padding` | 0.1 | Fractional domain padding for GoSPL mesh (avoids boundary artifacts) |
| `gospl_mesh_perturbation` | 0.3 | Grid randomization (0–1) |

:::info Coupling frequency tip
For models with slow erosion rates, you can set `gospl_coupling_frequency = 100` or higher to speed up computation. GoSPL will run less often but with accumulated time. Alternatively, use `gospl_coupling_mode = time` to couple at fixed model-time intervals regardless of step size.
:::

```cfg title="my_simulation.cfg"
[control]
surface_process_option = 11
surface_process_gospl_config_file = gospl_config.yml
gospl_coupling_mode = steps
gospl_coupling_frequency = 100      # Run GoSPL every 100th DynEarthSol time step
gospl_velocity_coupling = true      # Pass surface velocities to GoSPL
gospl_mesh_resolution = 500         # in meters
gospl_mesh_padding = 0.1            # extend GoSPL mesh 10 % beyond DES domain
gospl_mesh_perturbation = 0.3       # 30 % of random perturbations, +0.5/-0.5 x h
```

### The GoSPL YAML file

Create a YAML file for GoSPL settings. The coupling uses the `EnhancedModel`
from `gospl_extensions`, not stock GoSPL, so a standard GoSPL configuration may
not work. Start from the template below or from the
[bundled example](../../tutorial/advanced/couplinggospl.md#worked-example-a-gaussian-weak-zone-rift), and keep these
five sections: `domain`, `time`, `spl`, `diffusion` and `output`.

```yaml title="gospl_config.yml"
name: coupled_simulation

domain:
    npdata: ['./gospl_mesh','v','c','z']
    flowdir: 1
    seadepo: False
    bc: 'oooo'   # boundary conditions per edge N,E,S,W (o=open, f=fixed, w=wall)

output:
    dir: 'coupling_test' # Output directory

time:
  start: 0.0
  end: 1000000.0   # 1 Myr
  tout: 5000.0     # 5 kyr output interval
  dt: 1000.0       # 1 kyr time step (to be overwritten by DynEarthSol)

spl:
    K: 4.e-6
    d: 0.
    m: 0.4

diffusion:
    hillslopeKa: 0.2
    hillslopeKm: 1.0

sea:
    position: -10.

climate:
  - start: 0.
    uniform: 1
```

The keys you will change most often:

| Key in the YAML | What it sets |
|-----------------|--------------|
| `spl: K` | Bedrock river incision rate (erodibility) |
| `spl: m`, `spl: n` | Drainage-area and slope exponents of the stream power law |
| `diffusion: hillslopeKa` | Hillslope diffusivity, m²/yr |
| `domain: flowdir` | Flow routing (`6` is multi-direction) |
| `domain: bc` | Boundaries, in the order N,E,S,W (o=open, f=fixed, w=wall): e.g., `'wowo'` opens east and west closing north and south. The letters need GoSPL 2026.6.30 or later; earlier releases read only the digits `0` and `1`, in the order S,E,N,W |
| `domain: seadepo` | Marine deposition on or off |
| `sea: position` | Sea level in metres relative to the initial surface |

### Output timing

GoSPL writes output on its own clock, every `time: tout` years, but only at a
coupling event. Each event runs GoSPL for one step, and GoSPL checks for output
at that step's start and end. Its clock starts at `time: start` and advances by
the coupling interval, so it trails DES time by whatever has accumulated since
the last event. Three consequences:

- **Outputs snap to coupling events.** A file is written at the first coupling
  event at or after each multiple of `tout`, so outputs are exactly `tout` apart
  only when the actual coupling times land on those multiples. A configured
  interval that divides `tout` does not guarantee it. In `time` mode an event
  fires once the accumulated DES time reaches `gospl_coupling_interval_in_yr`,
  usually overshooting it by part of a DES step that is not carried over (see
  [Known limitations](#known-limitations)); in `steps` mode the interval in
  years follows DES's adaptive time step. Expect spacing near `tout`, off by up
  to one coupling interval.
- **A coupling interval longer than `tout` mislabels outputs.** Every event then
  writes, but the time stamped in the output is the nominal one,
  `start + k·tout`, which falls further behind the model time with each write.
  In `steps` mode the interval in years varies with DES's adaptive time step, so
  this can happen without you noticing.
- **`dt` and `end` still bound `tout`.** When GoSPL reads the YAML it raises
  `tout` to `dt` if smaller, and lowers it to `end − start` if
  `start + tout > end`, printing a one-line notice for each. Keep `dt ≤ tout`
  and `end` at least the DES run length, `max_time_in_yr`.

:::tip Align GoSPL and DES frames
Set `tout` equal to DES's `output_time_interval_in_yr` and couple at a divisor
of it. GoSPL frames still fall on coupling events, so they can sit up to one
coupling interval from the matching DES frame.
:::

## Running

Run from the directory that holds the GoSPL YAML: the path in
`surface_process_gospl_config_file` is resolved relative to the working
directory, not to the `.cfg` file.

```bash
./dynearthsol-gospl my_simulation.cfg
```

DynEarthSol will automatically:
1. Generate a mesh for GoSPL at startup
2. Exchange elevation data between the two models
3. Apply erosion/deposition changes to the DynEarthSol surface

In this example, 
- the mesh is generated automatically and saved as `gospl_mesh.npz` in your working directory.
- DynEarthSol outputs will be saved in the working directory.
- GoSPL outputs will be saved in the `coupling_test` directory. 

### Console output

Left unmitigated, GoSPL's own per-step logging would bury DES's progress
lines: a run coupling every 200 steps with DES reporting progress every
200000 steps would print roughly 4000 GoSPL lines between two DES progress
lines. To keep the log readable, DynEarthSol prints the first coupling
event in full as a setup check, then collapses every coupling event since
the last progress line into a single summary printed alongside it:

```
GoSPL: 5 couplings over 8.636e+02 yr, dh [-1.866e-04, 1.848e-02] m, net mean +1.095e-04 m, vel (m/yr) ...
```

This line reports the number of coupling events, the model years they
covered, the range and mean of the surface elevation change (`Δh`,
[erosion + diffusion only](#how-coupling-works)), and the velocity ranges
sent to GoSPL. It appears at DES's own reporting cadence — set by
`sim.info_display_step_interval` (see [Progress reporting](../../getting-started/run.md#progress-reporting))
— so a coarser interval means less GoSPL output too. GoSPL's `--- step done`
lines are filtered out; its `+++ Output` lines, and any errors or
instantaneous-velocity-fallback notices, are not and still print as they
happen.

## Visualizing results


A coupled run leaves two independent sets of output, in two different
formats, in two different places.

### DES3D's own output

Written to the working directory as usual. Convert it with `2vtk.py` and open
the result in ParaView or VisIt — see
[Visualizing outputs](../../getting-started/visualize.md) for the full workflow.

### GoSPL's own output

GoSPL writes its own time series directly in a ParaView-readable format — no
conversion step needed. Inside the directory named by the YAML's `output:
dir` (`coupling_test` in the template above), you'll find `gospl.xdmf` plus
two subdirectories, `h5/` and `xmf/`, that hold the data the `.xdmf` file
indexes. In ParaView: **File → Open**, pick `gospl.xdmf`, **Apply**.

To see both side by side, as in the [comparison figure of the
tutorial](../../tutorial/advanced/couplinggospl.md#exercise-1-run-the-reference-case), open DES3D's converted output and
GoSPL's `gospl.xdmf` in the same ParaView session.

### A starter ParaView state

Rather than building a scene from a blank canvas, download a bundled
ParaView state file with a GoSPL visualization — elevation and
erosion/deposition color maps, representations and camera already set up:

<a href={useBaseUrl('/downloads/des-gospl/gospl-visualization.pvsm')}>gospl-visualization.pvsm</a>

In ParaView: **File → Load State**, pick the downloaded file. The state
remembers the machine it was saved on, so ParaView will ask you to locate its
missing data source the first time you load it — point it at your own run's
`gospl.xdmf`, and the rest of the visualization (colors, opacity, camera)
applies automatically.

## Troubleshooting


### Build errors

| Message | Cause and fix |
|---------|---------------|
| `cannot find -lpython3.11`, or (macOS) `no such file` for `libpython3.11.dylib` | Wrong conda path. Make sure the `gospl` environment exists (e.g. `~/miniforge3/envs/gospl`) with Python 3.11, or update `CONDA_ENV_PATH` in the Makefile |
| `cannot find -lgospl_extensions` | Extensions built elsewhere. Update `GOSPL_EXT_DIR` in the Makefile |
| `gospl-driver.hpp: No such file` | `gospl_driver` is not in the DynEarthSol source directory |
| `ld: library 'python3.11' not found`, building `gospl_extensions` on macOS | Pass `PYTHON_LIBS="$CONDA_PREFIX/lib/libpython3.11.dylib"` to `make install-local`, as in [Install gospl_extensions](#install-gospl_extensions) |

### Runtime errors

| Message | Cause and fix |
|---------|---------------|
| `GoSPL not initialized`, or an `ImportError` for `gospl` | The GoSPL Python package was not found. Activate the environment: `conda activate gospl` |
| `No module named 'gospl_python_interface'` | Add the `gospl_extensions/cpp_interface` directory to `PYTHONPATH`, or use the `dynearthsol-gospl` wrapper |
| `The input file is not found`, or `Cannot find gospl_config.yml` | Run from the directory that holds the YAML, or use an absolute path |
| macOS: `Library not loaded: libgospl_extensions.so` | DES was built from an older checkout, or `gospl_extensions` moved since. Rebuild DES (`make clean`, then the build above, updating `GOSPL_EXT_DIR` if it moved) |
| macOS: `OMP: Error #15: ... libomp.dylib already initialized` | DES was built against a different `libomp` than the one the `gospl` environment loads at runtime. Rebuild with `CONDA_ENV_PATH` pointing at that environment, as in [Build DynEarthSol with GoSPL support](#build-dynearthsol-with-gospl-support) |

Most of these come from a path assumption. Nearly all are fixed by editing a
directory variable in the Makefile or by changing directory before running. To
avoid depending on the working directory, use an absolute path:
```cfg
surface_process_gospl_config_file = /full/path/to/gospl_config.yml
```

### GoSPL step failed (exit code 53)

```
Error in run_and_get_erosion: error code 77
[0] Unexpected state: bad hmax in TSAdaptChoose()
```

Any failed coupling step, this PETSc error included, stops the run with
[exit code `53`](../running/diagnostics.md#exit-codes) rather than skipping that step and
continuing: a failed call leaves GoSPL's surface already partly advanced, so
retrying or ignoring the failed interval would apply it twice.

This particular PETSc error was a round-off edge case in GoSPL's hillslope
and marine-deposition solvers' adaptive time stepper, tripped by the ~1 ulp
overshoot of the coupling interval's end time. It's fixed in
`gospl_extensions` (`create_enhanced_model()` now sets
`ts_exact_final_time = interpolate`); a plain `git clone` of
`gospl_extensions` per [Install gospl_extensions](#install-gospl_extensions)
already includes the fix.

### Simulation runs slowly

**Cause:** GoSPL is being called every time step.

**Solution:** Increase the coupling frequency:
```cfg
gospl_coupling_frequency = 200
```

**Cause:** GoSPL's math library, OpenBLAS in the conda environment, starts as
many threads as `OMP_NUM_THREADS` sets for DES. For a GoSPL mesh the size of
the bundled example's, they keep more cores busy without making the GoSPL step
faster.

**Solution:** Give OpenBLAS one thread when you launch DES. DES's own loops still
use `OMP_NUM_THREADS`:
```bash
OMP_NUM_THREADS=16 OPENBLAS_NUM_THREADS=1 ./dynearthsol-gospl my-case.cfg
```

A much finer `gospl_mesh_resolution` might gain from a few threads. The
[performance note](https://github.com/GeoFLAC/DynEarthSol/blob/master/gospl_driver/README.md#performance-note-gospls-threads)
in the DynEarthSol repository has the measurements, and the variables for other
math libraries.
