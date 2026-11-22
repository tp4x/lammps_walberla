/* ----------------------------------------------------------------------
   LAMMPS - Large-scale Atomic/Molecular Massively Parallel Simulator
   https://www.lammps.org/, Sandia National Laboratories
------------------------------------------------------------------------- */

#include "fix_gel_longitudinal.h"

#include "atom.h"
#include "comm.h"
#include "domain.h"
#include "error.h"
#include "force.h"
#include "group.h"
#include "update.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

using namespace LAMMPS_NS;
using namespace FixConst;

FixGelLongitudinal::FixGelLongitudinal(LAMMPS *lmp, int narg, char **arg) :
    Fix(lmp, narg, arg)
{
  if (narg != 9) error->all(FLERR, "Illegal fix gel/longitudinal command");
  const int center_group = group->find(arg[3]);
  if (center_group < 0) error->all(FLERR, "Fix gel/longitudinal center group does not exist");
  center_group_bit = group->bitmask[center_group];
  width = utils::numeric(FLERR, arg[4], false, lmp);
  bins = utils::inumeric(FLERR, arg[5], false, lmp);
  viscosity = utils::numeric(FLERR, arg[6], false, lmp);
  output_stride = utils::inumeric(FLERR, arg[7], false, lmp);
  if (!std::isfinite(width) || width <= 0.0 || bins < 2 || bins > 1024 ||
      !std::isfinite(viscosity) || viscosity < 0.0 || output_stride <= 0)
    error->all(FLERR, "Invalid fix gel/longitudinal width, bins, viscosity or output stride");
  nevery = 1;
  moments.resize(2 * bins);
  velocity.resize(bins);
  initial_velocity.resize(bins);
  taper.resize(bins - 1);
  constexpr double pi = 3.14159265358979323846;
  for (int link = 0; link < bins - 1; ++link) {
    const double face_distance = static_cast<double>(std::min(link + 1, bins - link - 1)) / bins;
    taper[link] = (1.0 - std::cos(pi * std::min(4.0 * face_distance, 1.0))) / 2.0;
  }

  if (comm->me == 0) {
    output = fopen(arg[8], "w");
    if (!output) error->one(FLERR, "Cannot open fix gel/longitudinal output file {}", arg[8]);
    fprintf(output, "# step center_x removed_interval removed_total delta_px");
    for (int link = 0; link < bins - 1; ++link) fprintf(output, " jump_%d", link);
    for (int bin = 0; bin < bins; ++bin) fprintf(output, " mass_%d", bin);
    fprintf(output, "\n");
  }
}

FixGelLongitudinal::~FixGelLongitudinal()
{
  if (output) fclose(output);
}

int FixGelLongitudinal::setmask()
{
  return END_OF_STEP;
}

void FixGelLongitudinal::init()
{
  if (domain->triclinic || domain->dimension != 3 || domain->xperiodic || width >= domain->xprd)
    error->all(FLERR, "Fix gel/longitudinal requires a 3D orthogonal box with nonperiodic x");
}

void FixGelLongitudinal::end_of_step()
{
  const auto step = update->ntimestep;
  const bool report = step % output_stride == 0;
  if (viscosity == 0.0 && !report) return;

  const auto atom_mass = [&](int i) {
    return atom->rmass ? atom->rmass[i] : atom->mass[atom->type[i]];
  };
  double center_moments[2] = {0.0, 0.0};
  for (int i = 0; i < atom->nlocal; ++i) {
    if (atom->mask[i] & center_group_bit) {
      const double mass = atom_mass(i);
      center_moments[0] += mass;
      center_moments[1] += mass * atom->x[i][0];
    }
  }
  MPI_Allreduce(MPI_IN_PLACE, center_moments, 2, MPI_DOUBLE, MPI_SUM, world);
  if (!(center_moments[0] > 0.0) || !std::isfinite(center_moments[1]))
    error->all(FLERR, "Fix gel/longitudinal center group has invalid mass or position");
  const double center = center_moments[1] / center_moments[0];
  const double left = center - width / 2.0;
  const double right = center + width / 2.0;
  if (left < domain->boxlo[0] || right > domain->boxhi[0])
    error->all(FLERR, "Fix gel/longitudinal slab moved outside the simulation box");

  const double dx = width / bins;
  const auto bin_index = [&](double x) {
    return x >= left && x < right ? std::min(bins - 1, static_cast<int>((x - left) / dx)) : -1;
  };
  std::fill(moments.begin(), moments.end(), 0.0);
  for (int i = 0; i < atom->nlocal; ++i) {
    if (!(atom->mask[i] & groupbit)) continue;
    const int bin = bin_index(atom->x[i][0]);
    if (bin < 0) continue;
    const double mass = atom_mass(i);
    moments[2 * bin] += mass;
    moments[2 * bin + 1] += mass * atom->v[i][0];
  }
  MPI_Allreduce(MPI_IN_PLACE, moments.data(), 2 * bins, MPI_DOUBLE, MPI_SUM, world);
  for (int bin = 0; bin < bins; ++bin) {
    const double mass = moments[2 * bin];
    const double momentum = moments[2 * bin + 1];
    if (!(mass > 0.0) || !std::isfinite(mass) || !std::isfinite(momentum))
      error->all(FLERR, "Fix gel/longitudinal bin {} has invalid mass or momentum", bin);
    velocity[bin] = momentum / mass;
  }
  initial_velocity = velocity;

  double removed = 0.0;
  double delta_px = 0.0;
  if (viscosity > 0.0) {
    // Interface force coefficient eta * face area / cell width.
    // mvv2e converts the inertial mass*speed^2 convention to energy.
    const double half_step_coefficient =
        viscosity * domain->yprd * domain->zprd * update->dt / (2.0 * dx * force->mvv2e);
    const auto damp = [&](int link) {
      const double m0 = moments[2 * link];
      const double m1 = moments[2 * (link + 1)];
      const double inverse_reduced_mass = 1.0 / m0 + 1.0 / m1;
      const double jump = velocity[link + 1] - velocity[link];
      const double exponent = -taper[link] * half_step_coefficient * inverse_reduced_mass;
      const double impulse = -std::expm1(exponent) * jump / inverse_reduced_mass;
      velocity[link] += impulse / m0;
      velocity[link + 1] -= impulse / m1;
      removed -= 0.5 * force->mvv2e * jump * jump * std::expm1(2.0 * exponent) /
          inverse_reduced_mass;
    };

    // Palindromic half-sweeps are second order in dt. Alternate sweep
    // orientation so neither edge is privileged over successive steps.
    for (int i = 0; i < bins - 1; ++i) damp(step % 2 ? i : bins - 2 - i);
    for (int i = bins - 2; i >= 0; --i) damp(step % 2 ? i : bins - 2 - i);

    for (int i = 0; i < atom->nlocal; ++i) {
      if (!(atom->mask[i] & groupbit)) continue;
      const int bin = bin_index(atom->x[i][0]);
      if (bin >= 0) atom->v[i][0] += velocity[bin] - initial_velocity[bin];
    }
    for (int bin = 0; bin < bins; ++bin)
      delta_px += moments[2 * bin] * (velocity[bin] - initial_velocity[bin]);
  }

  removed_pending += removed;
  removed_total += removed;
  if (report) {
    if (output) {
      fprintf(output, "%lld %.15g %.15g %.15g %.15g",
              static_cast<long long>(step), center, removed_pending, removed_total, delta_px);
      for (int link = 0; link < bins - 1; ++link)
        fprintf(output, " %.15g", initial_velocity[link + 1] - initial_velocity[link]);
      for (int bin = 0; bin < bins; ++bin) fprintf(output, " %.15g", moments[2 * bin]);
      fprintf(output, "\n");
      fflush(output);
    }
    removed_pending = 0.0;
  }
}
