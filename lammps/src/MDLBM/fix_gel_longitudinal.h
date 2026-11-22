/* ----------------------------------------------------------------------
   LAMMPS - Large-scale Atomic/Molecular Massively Parallel Simulator
   https://www.lammps.org/, Sandia National Laboratories
------------------------------------------------------------------------- */

#ifdef FIX_CLASS
// clang-format off
FixStyle(gel/longitudinal,FixGelLongitudinal);
// clang-format on
#else

#ifndef LMP_FIX_GEL_LONGITUDINAL_H
#define LMP_FIX_GEL_LONGITUDINAL_H

#include "fix.h"

#include <vector>

namespace LAMMPS_NS {

class FixGelLongitudinal : public Fix {
 public:
  FixGelLongitudinal(class LAMMPS *, int, char **);
  ~FixGelLongitudinal() override;
  int setmask() override;
  void init() override;
  void end_of_step() override;

 private:
  int center_group_bit;
  int bins;
  int output_stride;
  double width;
  double viscosity;
  double removed_pending = 0.0;
  double removed_total = 0.0;
  FILE *output = nullptr;
  std::vector<double> moments;
  std::vector<double> velocity;
  std::vector<double> initial_velocity;
  std::vector<double> taper;
};

}    // namespace LAMMPS_NS

#endif
#endif
