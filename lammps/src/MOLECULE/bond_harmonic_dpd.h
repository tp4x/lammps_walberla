#ifdef BOND_CLASS
// clang-format off
BondStyle(harmonic/dpd,BondHarmonicDPD);
// clang-format on
#else

#ifndef LMP_BOND_HARMONIC_DPD_H
#define LMP_BOND_HARMONIC_DPD_H

#include "bond_harmonic.h"

namespace LAMMPS_NS {

class BondHarmonicDPD : public BondHarmonic {
 public:
  using BondHarmonic::BondHarmonic;
  ~BondHarmonicDPD() override;
  void compute(int, int) override;
  void init_style() override;
  void coeff(int, char **) override;
  void write_restart(FILE *) override;
  void read_restart(FILE *) override;
  void write_data(FILE *) override;

 protected:
  void allocate() override;

 private:
  double *gamma = nullptr;
  double *temperature = nullptr;
  int *seed = nullptr;
  bool dissipative = false;
};

}    // namespace LAMMPS_NS

#endif
#endif
