# Sprint 5 — Finalization and Drought-Risk Assessment

**Project:** EO Data Finder — Finding Satellite Data  
**Student:** Adama SAMAKE  
**Group:** M80-103CB-26  
**University:** Moscow Aviation Institute (MAI)  
**Sprint status:** Implemented, tested, and demonstrated; final video published on GitHub Releases.

## 1. Sprint Goal

Finalize the EO Data Finder experimental MVP by adding an interpretable drought-risk classification, completing product-specific PDF reporting, validating the application, and delivering a final demonstration.

## 2. Implemented Features

- Completed an experimental **CHIRPS Percentile-Based Classification** for the Sikasso pilot area, with **High**, **Moderate**, and **Low** drought-risk categories.
- Compared selected monthly CHIRPS v3 precipitation against the **same calendar month** in the **1991–2020** historical baseline (30 years).
- Used historical precipitation percentiles **P10** and **P20** as classification thresholds:
  - **High:** observed rainfall ≤ P10.
  - **Moderate:** P10 < observed rainfall ≤ P20.
  - **Low:** observed rainfall > P20.
- Connected the displayed rainfall period and results to the selected product's analysis workflow, supporting comparisons between October 2025 and October 2026.
- Retained **Sentinel-2 NDVI** as a complementary vegetation indicator, including product-specific statistics and a preview map.
- Implemented **dynamic three-page PDF export** for the selected product, including cover metadata, an executive results summary, and NDVI/CHIRPS visualizations and scientific context.
- Improved the React Analysis Workspace and clarified the experimental interpretation of the indicators.

**Scientific scope:** The drought-risk category is calculated from **CHIRPS rainfall percentiles**, not from NDVI. We explored a combined CHIRPS–NDVI approach using historical scenes, but observed sensitivity to Sentinel-2 acquisition dates. We therefore kept the more transparent rainfall-only classification. The result is experimental and **not an official drought warning**.

## 3. Scientific Results

The pilot analyses use historical October rainfall thresholds from the 1991–2020 CHIRPS reference period:

| Indicator | Value |
|---|---:|
| Historical October mean | 96.08 mm |
| P10 threshold | 43.80 mm |
| P20 threshold | 62.93 mm |

| Pilot month | Observed rainfall | Rainfall anomaly | Experimental classification |
|---|---:|---:|---|
| October 2025 | 38.25 mm | −60.19% | **High** |
| October 2026 | 116.06 mm | +20.80% | **Low** |

NDVI results vary with the selected Sentinel-2 acquisition date; they support contextual interpretation of vegetation conditions but do not alter the rainfall-based classification.

## 4. Validation Results

- **Automated backend tests:** **37 passed**, with **2 non-blocking warnings**, using Pytest.
- **Frontend production build:** `pnpm run build` completed successfully.
- **Manual functional checks:** Sentinel-2 product selection, NDVI analysis display, CHIRPS comparison, drought-risk classification, and PDF export.
- **PDF reports:** Dynamic three-page output checked using selected analyses for 2025 and 2026.
- **Delivery:** Final Sprint 5 demonstration video uploaded and published as the GitHub release asset `EO-DATA-FINDER_S5-Final.mp4`.

## 5. Lessons from *The Phoenix Project*

*The Phoenix Project* by Gene Kim, Kevin Behr, and George Spafford illustrates how teams can improve software delivery by managing work effectively, identifying bottlenecks, and learning from feedback.

Three principles are particularly relevant to my EO Data Finder project.

**1. Flow — Improve the movement of work**

During Sprint 5, I divided the implementation into smaller tasks: rainfall classification, frontend integration, PDF generation, and testing. Completing and validating each component progressively helped me avoid unnecessary complexity and integration problems.

**2. Feedback — Detect problems early**

Automated tests and manual demonstrations provided feedback throughout development. By the end of Sprint 5, all 37 Python tests passed, and the React production build succeeded. These checks helped verify the application before the final demonstration.

**3. Continual Experimentation and Learning — Improve through experience**

I experimented with combining CHIRPS rainfall indicators and Sentinel-2 NDVI anomalies. However, the results were sensitive to satellite acquisition dates. Instead of adopting an insufficiently validated model, I retained the more transparent rainfall-percentile classification and documented NDVI as complementary evidence.

**What I will apply in future projects**

I will continue organizing development into small, testable tasks, obtaining feedback early, and documenting technical limitations. These practices are particularly important for scientific applications where the reliability and interpretation of results matter.

**Book reference:** Gene Kim, Kevin Behr, and George Spafford, *The Phoenix Project: A Novel About IT, DevOps, and Helping Your Business Win*, IT Revolution.

**Official publisher:** [The Phoenix Project — IT Revolution](https://itrevolution.com/product/the-phoenix-project/)

## 6. Sprint Retrospective and Limitations

**What went well:** The MVP now delivers a reproducible pilot rainfall-risk classification, complementary vegetation monitoring, and shareable PDF reports. Automated backend tests and the frontend build passed, and the final demonstration was published.

**Challenges:** NDVI depends on satellite scene dates, cloud filtering, and local imagery availability. Precipitation and vegetation indicators differ in temporal and spatial resolution; treating them as one validated model would overstate the evidence.

**Current limitations:** The application targets a Sikasso pilot area rather than nationwide operational monitoring. CHIRPS rainfall represents the configured pilot grid location and reference period. Local satellite and rainfall raster data are excluded from GitHub. The risk levels are experimental and should not be interpreted as official alerts.

**Future improvements:** Evaluate consistent multi-temporal vegetation baselines, extend spatial coverage, test additional seasons and locations, and assess the model against independent reference data before considering operational use.

## 7. Sprint 5 Deliverables

**Source code:**  
https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/tree/s5-prep

**Agile Project Board:**  
https://github.com/users/samake3699-ctrl/projects/1/views/1

**Final video release:**  
https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-5

**Final video asset:**  
https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/download/sprint-5/EO-DATA-FINDER_S5-Final.mp4
