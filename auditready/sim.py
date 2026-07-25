"""The simulation: a synthetic MA contract, a RADV-style audit, and one knob.

Deliberately simplified — this is a conversation starter, not an actuarial
model. Every assumption is a CLI flag so you can argue with it by running it.

The shape of the math (simplified from public descriptions of RADV):

  1. Build a contract of N enrollees. Each carries 0-5 HCCs drawn from a
     small synthetic catalog with realistic-ish RAF weights. Each HCC is
     either supported by chart documentation or not (probability =
     --unsupported).
  2. Payment: base monthly rate x (demographic RAF + sum of HCC RAFs) x 12.
     The overpayment attributable to an unsupported HCC is its RAF slice.
  3. Audit: CMS samples --sample enrollees, reviews every sampled HCC, finds
     the unsupported ones, computes the payment-error rate in the sample,
     and extrapolates that rate across the contract's annual payment.
  4. The knob: a pre-submission AI-assisted documentation review with
     --recall (share of unsupported codes it flags) and --precision (share
     of its flags that are truly unsupported). Every flag is reviewed by a
     human coder; confirmed unsupported codes are corrected or deleted
     BEFORE submission. The same audit then runs on the cleaned contract.

Both scenarios use identical contracts and identical audit samples (separate
seeded RNG streams), so the only difference measured is the review itself.
Everything is synthetic. No real member, plan, or payment data anywhere.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

# (hcc_label, raf_weight, prevalence_weight) — synthetic catalog, loosely
# shaped like common MA chronic-condition weights; not the CMS model.
HCC_CATALOG = [
    ("Diabetes with complications", 0.302, 22),
    ("Congestive heart failure", 0.331, 14),
    ("COPD", 0.335, 13),
    ("Vascular disease", 0.288, 12),
    ("Major depressive disorder", 0.299, 11),
    ("Morbid obesity", 0.250, 9),
    ("Rheumatoid arthritis", 0.421, 6),
    ("Specified heart arrhythmias", 0.268, 8),
    ("Chronic kidney disease, moderate", 0.237, 10),
    ("Substance use disorder, moderate", 0.329, 5),
]

DEMOGRAPHIC_RAF = 0.45  # age/sex/eligibility slice, kept constant for clarity


@dataclass
class HCC:
    label: str
    raf: float
    supported: bool


@dataclass
class Enrollee:
    eid: int
    hccs: list[HCC] = field(default_factory=list)

    def raf(self) -> float:
        return DEMOGRAPHIC_RAF + sum(h.raf for h in self.hccs)


@dataclass
class Scenario:
    label: str
    recoupment: float
    sample_error_rate: float
    flags_raised: int = 0
    flags_confirmed: int = 0
    coder_hours: float = 0.0


@dataclass
class SimResult:
    enrollees: int
    base_rate: float
    unsupported_rate: float
    total_hccs: int
    unsupported_hccs: int
    annual_payment: float
    true_overpayment: float
    sample_size: int
    baseline: Scenario | None = None
    with_review: Scenario | None = None


def build_contract(n: int, unsupported: float, rng: random.Random) -> list[Enrollee]:
    labels, rafs, weights = zip(*HCC_CATALOG)
    contract = []
    for eid in range(n):
        k = rng.choices([0, 1, 2, 3, 4, 5], weights=[18, 27, 24, 16, 10, 5])[0]
        picks = rng.choices(range(len(HCC_CATALOG)), weights=weights, k=k)
        hccs = [HCC(labels[i], rafs[i], rng.random() >= unsupported)
                for i in set(picks)]
        contract.append(Enrollee(eid, hccs))
    return contract


def annual_payment(contract: list[Enrollee], base_rate: float) -> float:
    return sum(e.raf() * base_rate * 12 for e in contract)


def overpayment(contract: list[Enrollee], base_rate: float) -> float:
    return sum(h.raf * base_rate * 12
               for e in contract for h in e.hccs if not h.supported)


def radv_audit(contract: list[Enrollee], base_rate: float,
               sample_ids: list[int]) -> tuple[float, float]:
    """Audit a fixed sample: payment-error rate in the sample, extrapolated
    across the contract's annual payment."""
    by_id = {e.eid: e for e in contract}
    sample = [by_id[i] for i in sample_ids]
    sample_pay = annual_payment(sample, base_rate)
    sample_over = overpayment(sample, base_rate)
    error_rate = (sample_over / sample_pay) if sample_pay else 0.0
    return error_rate, error_rate * annual_payment(contract, base_rate)


def run_review(contract: list[Enrollee], recall: float, precision: float,
               minutes_per_flag: float, rng: random.Random) -> tuple[int, int, float]:
    """Pre-submission AI-assisted review. Flags land on a human coder's desk;
    confirmed unsupported codes are corrected or deleted before submission
    (modeled as supported=True on the cleaned contract)."""
    confirmed = 0
    for e in contract:
        for h in e.hccs:
            if not h.supported and rng.random() < recall:
                confirmed += 1
                h.supported = True
    false_positives = (round(confirmed * (1 - precision) / precision)
                       if 0 < precision < 1 else 0)
    flags = confirmed + false_positives
    return flags, confirmed, flags * minutes_per_flag / 60.0


def simulate(n: int = 20000, base_rate: float = 1050.0, unsupported: float = 0.08,
             sample_size: int = 200, recall: float = 0.80, precision: float = 0.60,
             minutes_per_flag: float = 12.0, seed: int = 2027) -> SimResult:
    # Independent streams so the review is the ONLY difference between arms.
    rng_contract = random.Random(seed)
    rng_sample = random.Random(seed + 1)
    rng_review = random.Random(seed + 2)

    contract = build_contract(n, unsupported, rng_contract)
    sample_ids = rng_sample.sample([e.eid for e in contract],
                                   min(sample_size, n))

    result = SimResult(
        enrollees=n, base_rate=base_rate, unsupported_rate=unsupported,
        total_hccs=sum(len(e.hccs) for e in contract),
        unsupported_hccs=sum(1 for e in contract for h in e.hccs if not h.supported),
        annual_payment=annual_payment(contract, base_rate),
        true_overpayment=overpayment(contract, base_rate),
        sample_size=len(sample_ids))

    err, recoup = radv_audit(contract, base_rate, sample_ids)
    result.baseline = Scenario("no pre-submission review", recoup, err)

    flags, confirmed, hours = run_review(contract, recall, precision,
                                         minutes_per_flag, rng_review)
    err2, recoup2 = radv_audit(contract, base_rate, sample_ids)
    result.with_review = Scenario("AI-assisted review + human coders",
                                  recoup2, err2, flags, confirmed, hours)
    return result
