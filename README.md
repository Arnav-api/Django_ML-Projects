# Django_ML-Projects
A blend of ML with Django

### 🌐 Live Portfolio: [arnav-api.github.io/Portfolio](https://arnav-api.github.io/Portfolio/)

---

# 🛒 ProShop — AI-Powered E-Commerce Platform

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Azure%20HTTPS-0078D4?style=for-the-badge&logo=microsoftazure)](https://proshop-ecommerce.indiasouthcentral.cloudapp.azure.com/all-products/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)]()
[![Django](https://img.shields.io/badge/Django%20%2B%20DRF-092E20?style=for-the-badge&logo=django&logoColor=white)]()
[![YOLOv8](https://img.shields.io/badge/YOLOv8-93%25%20mAP%400.5-FF6F00?style=for-the-badge)]()
[![Docker](https://img.shields.io/badge/Docker%20Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)]()

> Full-stack Django e-commerce platform for used smartphones with automated **YOLOv8 damage detection & classification**, containerized with Docker Compose and deployed behind Nginx + Let's Encrypt HTTPS on Azure.

---

## 🎥 Quick Demo
<!-- Drop a 5–10s GIF at docs/demo.gif and link your Unlisted YouTube / Loom video below -->
<!-- ![ProShop YOLOv8 Demo](docs/demo.gif) -->

**[▶️ Watch full walkthrough](https://drive.google.com/file/d/1mxvD5X34D4EmqC5sRDFO6ic-EdG0JXg5/view?usp=sharing)**

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    U[User Browser] -->|HTTPS :443| N[Nginx Reverse Proxy]
    N -->|/static/| S[(Static Volume)]
    N -->|Proxy Pass| W[Django + Gunicorn]
    W --> R[(Redis Cache)]
    W --> D[(Supabase PostgreSQL)]
    W --> Y[YOLOv8l / YOLOv8m]
```

---

## 📊 Model Performance
| Task | Model | Dataset | Metric |
|------|-------|---------|--------|
| Damage Detection | `YOLOv8l` | 12,500 images | **93.2% mAP@0.5** |
| Damage Classification | `YOLOv8m` | 15,900 images | **98.352% mAP@0.5** |

<details>
<summary><b>⚙️ Production Deployment Stack (Click to expand)</b></summary>

- **Compute:** Azure VM (`Standard B2als v2`, Ubuntu) in `India South Central`
- **Networking & SSL:** Static Standard SKU Public IP, Azure DNS Label, Nginx reverse proxy with Certbot (Let's Encrypt) HTTPS redirect
- **Database:** Supabase (PostgreSQL) connected via environment variables
- **Caching & App Server:** Redis 7 + Gunicorn (`2 workers`, `4 threads`, `120s timeout`)
- **Model Hosting:** External `MODEL_URL` download on container startup so weights stay out of Git

</details>

<details>
<summary><b>🚀 Run Locally with Docker (Click to expand)</b></summary>

```bash
git clone https://github.com/Arnav-api/Django_ML-Projects.git
cd Django_ML-Projects/Ecommerce_Website
cp .env.example .env   # Fill in DATABASE_URL, SECRET_KEY, MODEL_URL
docker compose up -d --build
```

</details>

---
*Note: To optimize Azure for Students credit usage, the live VM is run on demand during testing and demo windows. If the live link is offline, check out the video demo above!*
