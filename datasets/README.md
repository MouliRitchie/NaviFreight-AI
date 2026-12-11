# Data organisation
- `raw/`: relevant uploaded originals (PortWatch, ministry PDFs, weather snapshots, freight report, fuel, vessel class reference, turnaround). Original HTML-like Shipping Tribune.csv is evidence, not a program. Vessel class ranges and weather snapshots are not independently authenticated; labels preserved.
- `source_only/`: BDI and mixed/partial route and berth evidence, **not used by the application or training**. BDI licensing and sufficient history unresolved; mixed rates have missing years; berth claims require current circulars. Do not redistribute source data publicly without checking terms.
- `../data/`: cleaned/selected runtime data and saved forecasts. These are the derived datasets, not new independent observations.
- Excluded completely: invalid-IMO individual vessel file; incomplete Paradip event file; future-dated mixed freight file; empty berth template; duplicate uploads; older historical reports, policy documents, non-major-port statistics, unusable all-missing weather file; legacy synthetic files and unverified named fleet. Original user files outside this ZIP are unchanged.

V4.0: former class ranges retained as research evidence only; data/verified_vessel_classes.csv is the published UNCTAD broad classification. No vessel-specific dimensions or availability are inferred from a class.
