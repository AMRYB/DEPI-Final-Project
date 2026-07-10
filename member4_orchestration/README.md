#  Member 4 — Orchestration, Visualization & DevOps Engineer

##  Responsibility
Tie all layers together with master orchestration, monitoring, and CI/CD. Visualize the final output for stakeholders.

---

##  Deliverables
-  End-to-end ADF master pipeline that chains Bronze → Silver → Gold
-  CI/CD pipelines on Azure DevOps for all code & infrastructure
-  Azure Monitor alerts and Log Analytics queries
-  Power BI dashboard with road change KPIs
-  Project documentation & data governance setup

---

##  Folder Structure

```
member4_orchestration/
├── master_pipeline/         # End-to-end ADF orchestration
├── ci_cd/                   # Azure DevOps pipelines & deployment
├── monitoring/              # Alerts, log queries, dashboards
└── powerbi/                 # PBIX file & data model docs
```

---

##  Tasks

1. **Master Orchestration**
   - Chain Member 1, 2, 3 pipelines into a single ADF master pipeline
   - Configure event-based and scheduled triggers
   - Implement retry policies and failure notifications
2. **CI/CD Pipelines**
   - Build, test, and deploy code on every merge to `main`
   - ARM templates for infrastructure deployment
   - Separate dev / prod environments
3. **Monitoring & Alerts**
   - Pipeline failure alerts
   - Data freshness alerts (e.g., no new tiles in 48 hrs)
   - Cost monitoring
4. **Power BI Dashboard**
   - Road additions over time
   - Coverage by region
   - Model accuracy trends
   - Operational cost
5. **Documentation**
   - Architecture diagrams
   - Runbooks
   - Data governance with Azure Purview

---

##  Inputs from All Members
- Member 1, 2, 3 pipelines
- `gold.vw_road_updates` view (Member 3)

##  Output
- Live Power BI dashboard
- Operational alerts in Teams / email
- Deployed CI/CD pipeline

---

##  Testing
```bash
pytest tests/test_pipeline.py
```
