// Opt-in rank-local wall-clock measurements for the coupled LAMMPS path.
#ifndef LMP_COUPLING_PROFILE_H
#define LMP_COUPLING_PROFILE_H

#include "lmptype.h"

#include <mpi.h>

#include <array>
#include <cerrno>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <limits>

namespace LAMMPS_NS::CouplingProfile {

enum Phase {
  LB_INTEGRATE, LB_HALO_EXTERNAL, INTERFACE_TOTAL, MD_SAMPLE, MD_SAMPLE_REDUCE,
  LB_FACE, LINK_FLUX_READ, LINK_FLUX_IMPOSE, RELAXATION_SAMPLE, VELOCITY_RELAXATION,
  LBM_X_PROFILE, LBM_X_PROFILE_REDUCE, LBM_X_PROFILE_WRITE, OBMD_PRE_EXCHANGE,
  OBMD_DELETE, OBMD_DELETE_SCAN, OBMD_DELETE_COLLECTIVES, OBMD_INSERT, OBMD_POST_FORCE,
  MDLBM_POST_FORCE, MDLBM_END_OF_STEP,
  PHASE_COUNT
};

inline constexpr std::array<const char *, PHASE_COUNT> names{
  "lb_integrate", "lb_halo_external", "interface_total", "md_sample",
  "md_sample_reduce", "lb_face", "link_flux_read", "link_flux_impose",
  "relaxation_sample", "velocity_relaxation", "lbm_x_profile",
  "lbm_x_profile_reduce", "lbm_x_profile_write", "obmd_pre_exchange",
  "obmd_delete", "obmd_delete_scan", "obmd_delete_collectives", "obmd_insert",
  "obmd_post_force", "mdlbm_post_force",
  "mdlbm_end_of_step"
};

inline bool enabled_flag(const char *name)
{
  const auto *value = std::getenv(name);
  return value && std::strcmp(value, "1") == 0;
}

struct Settings {
  bool enabled = enabled_flag("MULTIXSCALE_PROFILE");
  bool skip_profile_output = enabled_flag("MULTIXSCALE_PROFILE_SKIP_LBM_X");
  bool valid = true;
  bigint first = 1;
  bigint last = std::numeric_limits<bigint>::max();

  Settings()
  {
    if (!enabled) return;
    parse("MULTIXSCALE_PROFILE_START", first);
    parse("MULTIXSCALE_PROFILE_STOP", last);
    valid = valid && first <= last;
  }

 private:
  void parse(const char *name, bigint &result)
  {
    const char *raw = std::getenv(name);
    if (!raw) return;
    char *end = nullptr;
    errno = 0;
    const auto parsed = std::strtoll(raw, &end, 10);
    if (errno == ERANGE || raw == end || *end || parsed < 1 ||
        parsed > std::numeric_limits<bigint>::max()) {
      valid = false;
    } else {
      result = static_cast<bigint>(parsed);
    }
  }
};

inline const Settings &settings()
{
  static const Settings config;
  return config;
}

struct Totals {
  std::array<double, PHASE_COUNT> seconds{};
  std::array<unsigned long long, PHASE_COUNT> calls{};
};

inline Totals &totals()
{
  static Totals value;
  return value;
}

// Timers are inclusive. This keeps nested measurements explicitly attributable.
class Scope {
 public:
  Scope(Phase phase, bigint step) : phase(phase)
  {
    const auto &config = settings();
    active = config.enabled && step >= config.first && step <= config.last;
    if (active) started = MPI_Wtime();
  }

  ~Scope()
  {
    if (!active) return;
    auto &record = totals();
    record.seconds[phase] += MPI_Wtime() - started;
    ++record.calls[phase];
  }

  Scope(const Scope &) = delete;
  Scope &operator=(const Scope &) = delete;

 private:
  Phase phase;
  bool active;
  double started = 0.0;
};

// Called by post_run after LAMMPS stops the run timer. No per-step barriers.
inline bool write_report(MPI_Comm world, int rank)
{
  const auto &config = settings();
  const auto &record = totals();
  if (!config.enabled || (!record.calls[MDLBM_POST_FORCE] && !record.calls[MDLBM_END_OF_STEP]))
    return true;

  std::array<double, PHASE_COUNT> sum{}, minimum{}, maximum{};
  std::array<unsigned long long, PHASE_COUNT> min_calls{}, max_calls{};
  MPI_Reduce(record.seconds.data(), sum.data(), PHASE_COUNT, MPI_DOUBLE, MPI_SUM, 0, world);
  MPI_Reduce(record.seconds.data(), minimum.data(), PHASE_COUNT, MPI_DOUBLE, MPI_MIN, 0, world);
  MPI_Reduce(record.seconds.data(), maximum.data(), PHASE_COUNT, MPI_DOUBLE, MPI_MAX, 0, world);
  MPI_Reduce(record.calls.data(), min_calls.data(), PHASE_COUNT, MPI_UNSIGNED_LONG_LONG, MPI_MIN, 0, world);
  MPI_Reduce(record.calls.data(), max_calls.data(), PHASE_COUNT, MPI_UNSIGNED_LONG_LONG, MPI_MAX, 0, world);
  if (rank != 0) return true;
  int ranks;
  MPI_Comm_size(world, &ranks);
  std::ofstream out("coupling_profile.csv");
  out.precision(12);
  out << "phase,calls_min,calls_max,seconds_min,seconds_mean,seconds_max\n";
  for (size_t i = 0; i < names.size(); ++i)
    out << names[i] << ',' << min_calls[i] << ',' << max_calls[i] << ','
        << minimum[i] << ',' << sum[i] / ranks << ',' << maximum[i] << '\n';
  out.close();
  return static_cast<bool>(out);
}

}    // namespace LAMMPS_NS::CouplingProfile
#endif
