# Task 2: Thống nhất Phiên bản OWASP Juice Shop, Hướng dẫn Cài đặt & Xác nhận Môi trường Chung

- **Trạng thái:** Hoàn thành (Đã cài đặt và xác minh chạy bộ Unit Test + `nyc` coverage + nạp 10/10 unit mẫu trực tiếp trên mã nguồn thực)
- **Phụ trách chính:** TV1 | **Phối hợp:** Cả nhóm (TV1–TV5)

---

## 1. Phiên bản Khóa cứng (Baseline Version Lock)

Để bảo đảm tính nhất quán giữa toàn bộ 5 thành viên và kế thừa trực tiếp đối tượng hệ thống từ bài kiểm thử phi chức năng (Capacity Testing) trước đó, nhóm khóa cứng duy nhất một phiên bản:

| Thuộc tính | Giá trị chốt |
|---|---|
| **Ứng dụng (SUT)** | OWASP Juice Shop |
| **Repository nguồn** | `https://github.com/juice-shop/juice-shop` |
| **Git Tag** | **`v17.1.1`** |
| **Commit SHA** | **`39b46860612990ae18d499a20472172839fe8c77`** |
| **Docker Image chuẩn** | `bkimminich/juice-shop:v17.1.1` (Node.js v20.17.0, SQLite 3, MarsDB, cổng `3000`) |
| **Node.js hỗ trợ (`package.json#L266`)** | `engines.node: "18 - 22"` *(khuyến nghị **Node 20 LTS** để dựng full server từ source không lỗi native addon)* |

---

## 2. Hướng dẫn Cài đặt cho 5 Thành viên (2 Phương án Đồng bộ)

### Phương án A: Cài đặt từ Source Code (Bắt buộc cho Unit Testing – Task 5–9)

```powershell
# 1. Clone đúng phiên bản v17.1.1
git clone --branch v17.1.1 --depth 1 https://github.com/juice-shop/juice-shop.git juice-shop-v17.1.1
cd juice-shop-v17.1.1

# 2. Kiểm tra đúng commit 39b46860
git rev-parse HEAD
# Kỳ vọng: 39b46860612990ae18d499a20472172839fe8c77
```

- **Nếu dùng Node 20 LTS (`v20.x`) – Khuyến nghị cho chạy đầy đủ web + test:**
  ```powershell
  npm install
  npm run test:server   # Chạy Unit Tests + nyc coverage
  npm start             # Chạy ứng dụng tại http://localhost:3000
  ```
- **Nếu dùng Node 22 (`v22.x`) trên Windows – Fast Path cho Unit Testing 10 unit mẫu (đã kiểm chứng trực tiếp):**
  ```powershell
  npm install --ignore-scripts --no-audit --no-fund
  npm rebuild sqlite3
  # Chạy bộ Unit Test mẫu của nhóm bằng Mocha + ts-node + nyc:
  npx nyc --report-dir=./build/reports/coverage/server-tests mocha -r ts-node/register -r source-map-support/register --recursive "test/server/**/*.ts" --exclude "test/server/fileUploadSpec.ts"
  ```

### Phương án B: Chạy SUT qua Docker (Khuyến nghị cho Integration API Test & Cypress System Test – Task 12–16)

Dùng cùng image `v17.1.1` để mọi thành viên chạy API/E2E trên cùng trạng thái SQLite/MarsDB sạch, không bị khác biệt OS/Node/C++ Build Tools:

```powershell
docker run --rm -p 3000:3000 --name juiceshop-sut bkimminich/juice-shop:v17.1.1
```

Kiểm tra nhanh SUT đã sẵn sàng:
```powershell
Invoke-RestMethod http://127.0.0.1:3000/rest/admin/application-version
# Kỳ vọng: { "version": "17.1.1" }
```

---

## 3. Bộ lệnh Kiểm thử Chính thức của Dự án (`package.json#L50-L68`)

| Cấp độ kiểm thử | Lệnh chuẩn | Ghi chú |
|---|---|---|
| **Unit Test + Branch Coverage (C2)** | `npm run test:server` | Chạy Mocha + `ts-node` + `nyc`, xuất báo cáo HTML/LCOV tại `build/reports/coverage/server-tests/lcov-report/index.html` |
| **Chạy riêng 1 file Unit Test + Coverage** | `npx nyc --include="routes/coupon.ts" mocha -r ts-node/register test/server/couponSpec.ts` | Dùng trong Task 8–9 để đo chính xác C2 cho từng unit `U01–U10` |
| **Integration / API Test** | `npm run test:api` *(alias của `npm run frisby`)* | Chạy Jest (`ts-jest`) + Frisby trên `test/api/*Spec.ts` |
| **System / E2E Test** | `npm run cypress:open` hoặc `npm run cypress:run` | Chạy kịch bản Cypress trên `http://localhost:3000` |

---

## 4. Kết quả Xác nhận Thực tế trên Máy Kiểm chứng (Bằng chứng Trung thực)

| Hạng mục kiểm chứng | Kết quả thực tế | Bằng chứng lưu trữ |
|---|---|---|
| **Môi trường kiểm chứng** | Windows x64 • Git `2.51.0` • Node `v22.16.0` • npm `11.4.2` *(Docker không cài trên máy này)* | `evidence/task2-setup/verification_summary.json` |
| **Clone & kiểm tra mã nguồn `v17.1.1`** | **PASS** — Đúng commit `39b46860612990ae18d499a20472172839fe8c77` | `juice-shop-v17.1.1` |
| **Cài dependency backend + `sqlite3`** | **PASS** — `npm install --ignore-scripts` cài xong `2.215` gói; `npm rebuild sqlite3` thành công (`exit 0`) | `evidence/task2-setup/mocha_nyc_baseline.log` |
| **Chạy nền Mocha + `nyc` (`test/server/`)** | **196 passing (1s)**, 2 pending, 2 failing *(chạy 26/27 file, bỏ qua `fileUploadSpec.ts` phụ thuộc `libxmljs`)* | `evidence/task2-setup/mocha_nyc_baseline.log` |
| **Độ phủ nền (`nyc`) trước khi nhóm viết test mới** | **Statements:** `22.68% (706/3112)` • **Branches (C2):** `17.57% (209/1189)` • **Functions:** `16.87% (119/705)` • **Lines:** `20.48% (585/2856)` | `evidence/task2-setup/mocha_nyc_baseline.log` |
| **Kiểm chứng nạp thực tế 10 unit mẫu (`U01–U10`)** | **10/10 PASS** (`export_verified=true` cho cả 10 unit qua `node -r ts-node/register`, không phụ thuộc `libxmljs`) | `evidence/task2-setup/smoke_10_units_import.log` |

---

## 5. Lưu ý Xử lý Sự cố Môi trường (Đã phát hiện thực tế trên Windows + Node 22)

1. **`libxmljs@1.0.11` không có prebuilt binary cho Node 22 Windows (`node-v127-win32-x64.tar.gz` trả HTTP 404):**
   - *Ảnh hưởng:* Gây lỗi khi chạy `npm install` mặc định (thiếu C++ Build Tools/Python cho `node-gyp`) và khi chạy riêng `test/server/fileUploadSpec.ts` hoặc khởi động full server từ source trên Node 22.
   - *Cách xử lý chuẩn:* (i) Đối với Unit Testing 10 unit mẫu `U01–U10`, dùng `npm install --ignore-scripts && npm rebuild sqlite3` — cả 10/10 unit đều không import `libxmljs` và chạy trong 1 giây; (ii) Đối với chạy full ứng dụng web/API/Cypress, dùng **Node 20 LTS (`v20.17.0`)** hoặc chạy **Docker `bkimminich/juice-shop:v17.1.1`**.
2. **2 test `jwtForgedChallenge` trong `test/server/verifySpec.ts` fail trên Windows/Node 22:**
   - Đây là file test CTF sẵn có của dự án gốc (không thuộc 10 unit của nhóm), bị ảnh hưởng bởi chế độ bảo mật OpenSSL 3 / `safetyMode` trên Windows. Không ảnh hưởng đến bất kỳ unit nào trong `U01–U10`.
3. **Lỗi `tsc` trên `node_modules/@types/lodash` và `@babel/types`:**
   - Do `juice-shop v17.1.1` dùng `typescript ~4.6.0` nhưng không commit `package-lock.json` nên npm tải bản `@types` mới hơn (đó là lý do `package.json#L56` gốc phải viết `npm run --silent build:server || cd .`). Chạy test qua `ts-node/register` (mặc định của `npm run test:server`) không bị ảnh hưởng.
