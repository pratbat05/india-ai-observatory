"""Observations computed from the records on screen. Each returns nothing if the data is too thin."""
from .data import PHASES


def observations(ev):
    n, out = len(ev), []
    if n < 10:
        return out
    phase = ev["phase"].value_counts()
    intent, running = phase.get("Stated intent", 0), phase.get("Under way or operating", 0)
    out.append(f"<b>{intent} of {n} developments are still only stated intent.</b> {running} are reported as under way or "
               f"operating, and {phase.get('MoU signed', 0)} rest on a signed MoU.")
    lens = ev[ev["safl_lens"].map(bool)]
    if len(lens):
        union = (lens["state"] == "Union").sum()
        out.append(f"<b>{len(lens)} of {n} developments concern how AI systems are assessed, built safely or controlled.</b> "
                   f"{union} of those are national and {len(lens) - union} come from the states. "
                   f"{lens['safl_lens'].map(lambda x: 'Assessment' in x).sum()} involve testing or evaluating AI.")
    official = ev["evidence_confidence"].isin(["E1", "E2"])
    states = ev["state"] != "Union"
    out.append(f"<b>{official.sum()} of {n} developments have an official source.</b> Among the states it is "
               f"{(official & states).sum()} of {states.sum()}, and several state portals could not be reached.")
    rupees = ev[ev["funding_currency"] == "INR"]
    deals = rupees[rupees["funding_status"] == "Proposed investment, not public spending"]
    if len(deals):
        text = (f"<b>₹{deals['funding_amount'].sum() / 1e12:.1f} lakh crore of investment is proposed across {len(deals)} "
                "rupee-valued deals.</b> These are stated intentions. No source read here confirms any of it as spent.")
        for e in rupees[rupees["funding_status"] == "Cancelled"].itertuples():
            text += f" A further ₹{e.funding_amount / 1e7:,.0f} crore deal in {e.state} was cancelled."
        out.append(text)
    return out


assert set(PHASES) >= {"Stated intent", "MoU signed", "Under way or operating"}
