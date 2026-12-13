#pragma once
#include <cstdint>
#include <string>
#include <vector>

namespace pc::future {
// Design boundary only. There is deliberately no registration or default policy.
struct SourceVersion {
    std::string schema, athena, root, mass_convention;
};
struct Ordinal {
    std::uint64_t entry;
    std::uint32_t collection, index;
};
struct SourceEscape {
    Ordinal ordinal;
    std::vector<std::uint8_t> original;
    std::string reason;
};
struct RationalText {
    std::string numerator, positive_denominator;
};
struct SignedPair {
    Ordinal first, second;
    RationalText cross_lower, cross_upper, absolute_error_budget;
};
struct NoncausalAudit {
    virtual ~NoncausalAudit() = default;
    virtual bool supports_muon(const SourceVersion&) const = 0;
    virtual RationalText muon_mass_mev(const SourceVersion&) const = 0;
    virtual bool check_mixed_subset(const std::vector<SourceEscape>&,
                                    const std::vector<SignedPair>&,
                                    const RationalText& absolute_budget) const = 0;
};
}
