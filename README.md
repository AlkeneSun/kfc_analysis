# KFC Store Data Synchronization Asset (KFC 门店自动数据提取引擎)

A high-performance LBS synchronization tool specialized in mapping the backend logic of the KFC (98kaquan) architecture. It fully automates the dynamic alignment of administrative regions, evades strict HTTP firewalls via footprint stabilization, and translates BD-09 geo-matrices into precise Amap (GCJ-02) outputs natively. 

## Key Features

1. **Intelligent Dynamic Mapping**: 
   Bypasses the generic requirement for city codes. This script leverages the `getCity` upstream map-API to dynamically seek the internal `gbCityCode`, `gbLatitude`, and `gbLongitude` parameters specific to the target Chinese city.
2. **Defensive Rate-Limiting**: 
   The execution sequence prevents standard `WAF` blockades with explicit `Platform: H5` tagging, rigid `JA3` headers, simulated millisecond human-reading intervals (`3.5~7s`), and automatically throttles using `Exponential Limit Backoffs` upon tracking internal 500 server crashes.
3. **Advanced LBS Processing**: 
   Outputs natively structured LBS coordinates, resolving legacy Chinese Mapping offset (BD09 -> GCJ02).
4. **Resilient Pagination Engine**: 
   Analyzes overlapping packet clusters per page to natively shut down backend pagination loops without failing the extraction task.

## Prerequisite Installation

Launch your console explicitly to download dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start Manual

Provide your target municipality via parameters:
```bash
python kfc_data_sync.py --city <Your_Chinese_City_Name>
```

**Example Runtime**:
```bash
python kfc_data_sync.py --city 天津
```

## Deployed Manifest Format

All raw components extracted dynamically will yield into the root branch logic via nested structures:
- `<city_name>_kfc_stores_data.json` - Complete deeply-nested backend dataset encompassing original API loads.
- `<city_name>_kfc_stores_data.xlsx` - A polished flattened table containing native operational statuses, address descriptions, and exact native lat/lon structures suitable for BI Dashboard uploads.
