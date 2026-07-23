# Operator & Safety Manager User Manual

This manual guides plant supervisors, safety managers, and operators on utilizing the **PPE Safety Platform** to monitor safety gear compliance and manage active violations.

---

## 📹 Live CCTV Monitoring

The **Live CCTV** panel serves as the primary visual display console for plant safety monitoring.

1. **Selecting Feeds**: Choose a configured camera from the selector dropdown menu.
2. **Connecting Streams**: Click the **Connect Live Feed** button. This establishes a WebSocket stream to the backend, enabling the YOLOv11 model to run real-time predictions.
3. **Reading Overlays**:
   - **Green Boxes**: Worker is safe and fully compliant.
   - **Orange Boxes**: Warning. Exactly one mandatory item is missing.
   - **Red Boxes**: Violation or Critical severity. Two or more mandatory items are missing.
4. **Restricted Areas (Polygons)**: Purple polygon boundaries designate restricted zones. Workers entering these shapes will automatically be evaluated against the strict safety policies associated with that specific region.

---

## ⚠️ Violations Audit Log

When a compliance check fails, the Safety Compliance Engine logs an incident in the system.

1. **Viewing Incidents**: Navigate to **Violations Log** to display a spreadsheet-style table of safety violations.
2. **Filtering Logs**: Filter entries by severity (WARNING, VIOLATION, CRITICAL) or search for specific workers and camera names.
3. **Resolving Violations**:
   - Click the **Resolve Action** button on an active row.
   - A modal will prompt you to enter the **Resolution Supervisor** name and details of the corrective actions taken (e.g. "Supplied safety helmet to worker").
   - Click **Commit Resolution**. This updates the database and marks the incident resolved.

---

## 📊 Analytics Dashboard

The **Analytics** view aggregates statistical charts of compliance rates.

- **PPE Category Compliance Rates**: Displays percentage compliance for helmets, vests, gloves, goggles, and safety boots.
- **Severity Distribution Ratio**: Pie chart illustrating the proportions of SAFE, WARNING, VIOLATION, and CRITICAL classifications.
- **Comparative Zone Compliance**: Stacked bar charts comparing violation rates across Zone A, B, and C.
- **Exporting CSV Logs**: Download spreadsheet reports of filtered safety violations for compliance auditing.
