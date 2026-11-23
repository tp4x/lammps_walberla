#include "bond_harmonic_dpd.h"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>

#include "atom.h"
#include "comm.h"
#include "error.h"
#include "force.h"
#include "math_const.h"
#include "memory.h"
#include "neighbor.h"
#include "update.h"

using namespace LAMMPS_NS;

namespace {

// SplitMix64 finalizer. Keying by sorted atom IDs keeps the same axial scalar
// when a cross-rank bond is evaluated in opposite orders with Newton bond off.
std::uint64_t mix(std::uint64_t value)
{
  value = (value ^ (value >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
  value = (value ^ (value >> 27)) * UINT64_C(0x94d049bb133111eb);
  return value ^ (value >> 31);
}

double gaussian(tagint left, tagint right, bigint step, int type, int seed)
{
  const std::uint64_t key = mix(static_cast<std::uint64_t>(seed)) ^
      mix(static_cast<std::uint64_t>(step) + UINT64_C(0x9e3779b97f4a7c15)) ^
      mix(static_cast<std::uint64_t>(std::min(left, right)) + UINT64_C(0xd1b54a32d192ed03)) ^
      mix(static_cast<std::uint64_t>(std::max(left, right)) + UINT64_C(0x94d049bb133111eb)) ^
      mix(static_cast<std::uint64_t>(type) + UINT64_C(0xbf58476d1ce4e5b9));
  const double first = (static_cast<double>(mix(key) >> 11) + 1.0) * 0x1p-53;
  const double second = static_cast<double>(mix(key + UINT64_C(0x9e3779b97f4a7c15)) >> 11) * 0x1p-53;
  return std::sqrt(-2.0 * std::log(first)) * std::cos(MathConst::MY_2PI * second);
}

}    // namespace

BondHarmonicDPD::~BondHarmonicDPD()
{
  if (allocated && !copymode) {
    memory->destroy(gamma);
    memory->destroy(temperature);
    memory->destroy(seed);
  }
}

void BondHarmonicDPD::allocate()
{
  BondHarmonic::allocate();
  const int size = atom->nbondtypes + 1;
  memory->create(gamma, size, "bond:gamma");
  memory->create(temperature, size, "bond:temperature");
  memory->create(seed, size, "bond:seed");
}

void BondHarmonicDPD::coeff(int narg, char **arg)
{
  if (narg != 6)
    error->all(FLERR, "Bond harmonic/dpd coefficients require type K r0 gamma temperature seed");
  const double damping = utils::numeric(FLERR, arg[3], false, lmp);
  const double target = utils::numeric(FLERR, arg[4], false, lmp);
  const int random_seed = utils::inumeric(FLERR, arg[5], false, lmp);
  if (!std::isfinite(damping) || damping < 0 || !std::isfinite(target) || target < 0 ||
      random_seed <= 0)
    error->all(FLERR, "Invalid gamma, temperature or seed for bond harmonic/dpd");
  BondHarmonic::coeff(3, arg);
  int first, last;
  utils::bounds(FLERR, arg[0], 1, atom->nbondtypes, first, last, error);
  for (int i = first; i <= last; ++i) {
    gamma[i] = damping;
    temperature[i] = target;
    seed[i] = random_seed;
  }
}

void BondHarmonicDPD::init_style()
{
  dissipative = false;
  for (int type = 1; type <= atom->nbondtypes; ++type)
    dissipative = dissipative || gamma[type] > 0.0;
  if (!dissipative) return;
  if (!comm->ghost_velocity)
    error->all(FLERR, "Bond harmonic/dpd requires comm_modify vel yes");
  if (std::strcmp(update->unit_style, "lj") != 0)
    error->all(FLERR, "Bond harmonic/dpd with nonzero gamma requires units lj");
}

void BondHarmonicDPD::compute(int eflag, int vflag)
{
  BondHarmonic::compute(eflag, vflag);
  if (!dissipative) return;

  const int nlocal = atom->nlocal;
  const int newton_bond = force->newton_bond;
  for (int n = 0; n < neighbor->nbondlist; ++n) {
    const int *bond = neighbor->bondlist[n];
    const int i = bond[0], j = bond[1], type = bond[2];
    if (gamma[type] == 0.0) continue;
    double separation[3], rsq = 0.0, dot = 0.0;
    for (int axis = 0; axis < 3; ++axis) {
      separation[axis] = atom->x[i][axis] - atom->x[j][axis];
      rsq += separation[axis] * separation[axis];
      dot += separation[axis] * (atom->v[i][axis] - atom->v[j][axis]);
    }
    if (rsq == 0.0) continue;

    double radial_force = -gamma[type] * dot / rsq;
    if (temperature[type] > 0.0) {
      const double random_scale =
          std::sqrt(2.0 * gamma[type] * force->boltz * temperature[type] / (rsq * update->dt));
      radial_force += random_scale * gaussian(atom->tag[i], atom->tag[j], update->ntimestep, type,
                                              seed[type]);
    }
    for (int axis = 0; axis < 3; ++axis) {
      const double increment = radial_force * separation[axis];
      if (newton_bond || i < nlocal) atom->f[i][axis] += increment;
      if (newton_bond || j < nlocal) atom->f[j][axis] -= increment;
    }
    if (vflag_either)
      ev_tally(i, j, nlocal, newton_bond, 0.0, radial_force, separation[0], separation[1],
               separation[2]);
  }
}

void BondHarmonicDPD::write_restart(FILE *fp)
{
  BondHarmonic::write_restart(fp);
  fwrite(&gamma[1], sizeof(double), atom->nbondtypes, fp);
  fwrite(&temperature[1], sizeof(double), atom->nbondtypes, fp);
  fwrite(&seed[1], sizeof(int), atom->nbondtypes, fp);
}

void BondHarmonicDPD::read_restart(FILE *fp)
{
  BondHarmonic::read_restart(fp);
  if (comm->me == 0) {
    utils::sfread(FLERR, &gamma[1], sizeof(double), atom->nbondtypes, fp, nullptr, error);
    utils::sfread(FLERR, &temperature[1], sizeof(double), atom->nbondtypes, fp, nullptr, error);
    utils::sfread(FLERR, &seed[1], sizeof(int), atom->nbondtypes, fp, nullptr, error);
  }
  MPI_Bcast(&gamma[1], atom->nbondtypes, MPI_DOUBLE, 0, world);
  MPI_Bcast(&temperature[1], atom->nbondtypes, MPI_DOUBLE, 0, world);
  MPI_Bcast(&seed[1], atom->nbondtypes, MPI_INT, 0, world);
}

void BondHarmonicDPD::write_data(FILE *fp)
{
  for (int i = 1; i <= atom->nbondtypes; ++i)
    fprintf(fp, "%d %.17g %.17g %.17g %.17g %d\n", i, k[i], r0[i], gamma[i], temperature[i],
            seed[i]);
}
