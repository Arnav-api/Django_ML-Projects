# ProShop E-Commerce — Performance & Scalability Benchmarks

## Test Environment
- **Infrastructure:** Azure VM (2 vCPU, 3.8 GiB RAM, 2 GiB swap file)
- **Baseline (Sync):** Nginx -> Gunicorn (2 workers x 4 threads) -> Django + synchronous YOLOv8 inference inside request threads
- **Phase 1 (Async ML):** Added Redis + Celery worker (`--concurrency=1`) with singleton-cached YOLOv8 models
- **Phase 2 (Web Optimization):** Added Django `Paginator` (12 items/page) to `GET /all-products/` and changed `POST /signup/` redirect from `all_products` to the lightweight `/ecommerce/` landing page
- **Load Generator:** Locust (`https://proshop-ecommerce.indiasouthcentral.cloudapp.azure.com`)

---

## Phase 1: Decoupling ML Inference (5 Concurrent Users)

| Metric | Before Celery (Sync) | After Celery (Async) | Improvement |
|---|---|---|---|
| **`web-1` RAM Usage** | 3.148 GiB (83.59%) | **454.4 MiB (11.78%)** | **-85.9% RAM** (7x lighter) |
| **`celery-1` RAM / CPU** | Idle (14.29 MiB / 0.08%) | **1.222 GiB / 77.67% CPU** | Models cached & offloaded |
| **`POST /selling/` Median** | 27,000 ms | **1,000 ms** | **27x faster** |
| **`POST /selling/` 95th %ile** | 84,000 ms | **2,000 ms** | **42x faster** |
| **`GET /all-products/` Median** | 1,200 ms | **910 ms** | **-24%** |
| **`GET /all-products/` 95th %ile** | 5,400 ms | **2,000 ms** | **-63%** |
| **`GET /ecommerce/` 95th %ile** | 3,600 ms | **420 ms** | **8.6x faster** |
| **Total Throughput (RPS)** | 0.6 RPS | **1.9 RPS** | **3.2x higher** |
| **Aggregated Median / p95** | 860 / 15,000 ms | **800 / 2,200 ms** | **6.8x faster p95** |
| **Failure Rate** | 0% | **0%** | Clean run |

---

## Phase 2: Saturation Curve Before Pagination (After Celery Only)

| Metric | 5 Users | 20 Users | 40 Users | 50 Users |
|---|---|---|---|---|
| **Throughput (RPS)** | 1.9 | 2.2 | 3.0 | 1.8 |
| **Failures** | 0 (0%) | 0 (0%) | 1 (0.3%) | 3 (1%) |
| **`web-1` RAM** | 454.4 MiB | 485.3 MiB | 486.4 MiB | 492.1 MiB |
| **`celery-1` RAM / CPU** | 1.222 GiB / 77.67% | 1.239 GiB / 100.16% | 1.239 GiB / 101.04% | 1.240 GiB / 100.23% |
| **`POST /selling/` Median / p95** | 1,000 / 2,000 ms | 1,400 / 3,700 ms | 1,500 / 2,900 ms | 1,700 / 6,200 ms |
| **`GET /all-products/` Median / p95** | 910 / 2,000 ms | 5,000 / 19,000 ms | 8,800 / 66,000 ms | 9,500 / 102,000 ms |
| **`GET /all-products/` Avg Size** | 108.3 KB | 207.7 KB | 358.8 KB | 425.9 KB |
| **`POST /signup/` Median / p95** | 3,700 ms | 7,800 / 23,000 ms | 56,000 / 156,673 ms | 74,000 / 222,769 ms |
| **Aggregated Median / p95** | 800 / 2,200 ms | 2,300 / 14,000 ms | 3,500 / 58,000 ms | 4,100 / 70,000 ms |

---

## Phase 3: After Pagination & Signup Redirect Fix (40 & 50 Concurrent Users)

| Metric | 40 Users (Before Fix) | 40 Users (After Fix) | 50 Users (Before Fix) | 50 Users (After Fix) |
|---|---|---|---|---|
| **Total Requests / Fails** | 358 / 1 (0.3%) | **1,861 / 0 (0%)** | 284 / 3 (1%) | **5,363 / 0 (0%)** |
| **Throughput (RPS)** | 3.0 RPS | **14.9 RPS** (5.0x) | 1.8 RPS | **18.0 RPS** (10.0x) |
| **`GET /all-products/` Median / p95** | 8,800 / 66,000 ms | **810 / 1,800 ms** | 9,500 / 102,000 ms | **880 / 2,200 ms** |
| **`GET /all-products/` Avg Size** | 358.8 KB | **18.9 KB** (-94.7%) | 425.9 KB | **18.9 KB** (-95.6%) |
| **`POST /signup/` Median / p95** | 56,000 / 156,673 ms | **3,000 / 5,900 ms** | 74,000 / 222,769 ms | **3,800 / 4,270 ms** |
| **`POST /selling/` Median / p95** | 1,500 / 2,900 ms | **1,300 / 2,400 ms** | 1,700 / 6,200 ms | **1,300 / 2,400 ms** |
| **`GET /ecommerce/` Median / p95** | 300 / 2,800 ms | **250 / 1,100 ms** | 270 / 2,400 ms | **290 / 1,300 ms** |
| **Aggregated Median / p95 / p99** | 3,500 / 58,000 / 116,000 ms | **830 / 2,200 / 3,600 ms** | 4,100 / 70,000 / 165,000 ms | **900 / 2,300 / 3,600 ms** |

---

## Final 50-User Per-Endpoint Breakdown (After All Optimizations)

| Method & Endpoint | Requests | Failures | Median (ms) | p95 (ms) | p99 (ms) | Avg Size | Current RPS |
|---|---|---|---|---|---|---|---|
| `GET /all-products/` | 2,625 | 0 | 880 | 2,200 | 3,300 | 18.9 KB | 8.3 |
| `GET /ecommerce/` | 1,366 | 0 | 290 | 1,300 | 2,000 | 5.0 KB | 4.6 |
| `GET /selling/ (CSRF)` | 678 | 0 | 1,300 | 3,400 | 5,000 | 36.1 KB | 2.4 |
| `GET /signup/ (CSRF)` | 8 | 0 | 1,400 | 2,155 | 2,155 | 2.1 KB | 0.0 |
| `POST /selling/ (AI Inference)` | 676 | 0 | 1,300 | 2,400 | 3,300 | 1.3 KB | 2.7 |
| `POST /signup/` | 10 | 0 | 3,800 | 4,270 | 4,270 | 5.0 KB | 0.0 |
| **Aggregated** | **5,363** | **0 (0%)** | **900** | **2,300** | **3,600** | **15.3 KB** | **18.0** |

---

## Key Takeaways
1. **ML Inference Decoupled & Memory Wall Eliminated:** Offloading YOLOv8 to Celery + Redis with singleton caching reduced `web-1` RAM by **85.9%** (3.148 GiB -> 454.4 MiB) and cut `POST /selling/` upload latency by **27x-42x** at 5 users, with zero memory leaks through 50 concurrent users.
2. **Eliminated the 40-50 User Web Bottleneck:** Paginating `GET /all-products/` (12 items/page) shrank its payload by **95.6%** (425.9 KB -> 18.9 KB), dropping p95 latency from **102 s -> 2.2 s** at 50 users.
3. **Fixed Signup Tail Latency:** Redirecting `POST /signup/` to `/ecommerce/` instead of the heavy product listing dropped p95 latency from **222.8 s -> 4.3 s** at 50 users.
4. **10x Higher Sustained Throughput at 50 Users:** Overall capacity jumped from **1.8 RPS (1% failures)** to **18.0 RPS (0% failures across 5,363 requests)** on the exact same 2-vCPU / 3.8 GiB Azure VM.
