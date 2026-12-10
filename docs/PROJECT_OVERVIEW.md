# CropHive — Project Overview

- **Project Name:** CropHive
- **Problem Statement ID:** SIH26033 (Smart India Hackathon 2026)
- **Theme:** Agriculture, FoodTech & Rural Development
- **Category:** Software
- **Team:** Team Mavericks

## 1. Problem Statement Analysis

> *"Multiple intermediaries reduce farmers earnings and increase consumer prices."*

In traditional Indian agricultural supply chains, produce passes through multiple layers of commission agents, village aggregators, mandi brokers, wholesalers, and sub-wholesalers before reaching retailers, HORECA businesses, institutional buyers, or end consumers. This creates four structural failures:

1. **Margin Compression for Farmers:** Smallholder farmers lack direct market access, price transparency, and bulk logistics leverage, forcing them to accept distress-sale prices at the farm gate.
2. **Price Inflation for Buyers:** Each intermediary adds handling, commission, and wastage markups without proportional value addition.
3. **Fragmentation & Quality Opacity:** Small, scattered farm lots cannot easily fulfill bulk institutional orders, and inconsistent grading causes disputes and rejections.
4. **Information Asymmetry:** Farmers lack forward demand signals (2–4 weeks ahead) and transparent reference pricing (mandi + transport + deductions), leading to gluts, post-harvest spoilage, and suboptimal crop planning.

## 2. Product Vision

CropHive is an integrated **farm-to-buyer agricultural supply-chain marketplace** connecting farmers, Farmer Producer Organizations (FPOs), consumers, retailers, HORECA/institutional buyers, and transporters on a single coordinated platform.

Rather than functioning as a simple produce listing board, CropHive connects the complete transaction lifecycle:

```
Farmer Registration → Crop Listing → Price Discovery → Buyer Discovery
→ Order Placement → Quality Verification → Order Aggregation
→ Logistics Coordination → Delivery Verification → Payment Settlement
→ Transaction Feedback & Dispute Resolution
```

## 3. Workspace & Environment Discovery (Phase 0)

| Item | Observed State in `c:\CropHive` |
| --- | --- |
| Existing Files | `.git/` (branch `main`, 1 commit `8d557d9 Initial commit`), `README.md` (10 bytes: `# CropHive`) |
| Existing Code / DB | None (greenfield repository) |
| Python | `Python 3.14.4` with `pip 26.0.1` (`C:\Users\HP\AppData\Local\Python\bin\python.exe`) |
| Node.js | Present in PATH (`C:\Users\HP\AppData\Local\pi-node\current`); requires non-sandboxed execution on Windows if junction-restricted |
| Git | `git version 2.55.0.windows.3` |
| Docker / Postgres / Redis | Not installed on host machine (`docker` not found; `psql` / `redis-server` not in PATH) |

## 4. Core Principles

1. **Engineering before appearance:** Correct business logic, transactional integrity, and server-side RBAC take precedence over visual polish.
2. **Honest implementation:** Simulated adapters (payments, mandi feeds, cold storage, credit, ONDC) are explicitly labelled `SIMULATED` in both the UI and `FEATURE_STATUS.md`.
3. **Traceable metrics:** Every dashboard statistic is computed from persisted database records.
4. **Low-bandwidth & multilingual first:** Farmer interfaces prioritize English, Tamil, and Hindi with simple navigation, large touch targets, pagination, and text fallbacks.
