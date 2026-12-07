# Task 1: Thiết lập Repository GitHub, Cấu trúc Thư mục & Quy ước Làm việc Nhóm

- **Trạng thái:** Hoàn thành (Sẵn sàng push lên GitHub remote)
- **Phụ trách chính:** TV1 | **Phối hợp:** Cả nhóm (TV1–TV5)
- **Mục tiêu:** Thiết lập kho lưu trữ tập trung để quản lý toàn bộ tài liệu thiết kế kiểm thử, mã nguồn kiểm thử tự động (Unit / Integration / System), bằng chứng chạy test và báo cáo tổng hợp cho dự án **OWASP Juice Shop `v17.1.1`**.

---

## 1. Cấu trúc thư mục chuẩn của Repository

```text
juiceshop-btvn-testing/
├── .github/
│   └── pull_request_template.md          # Mẫu PR bắt buộc kiểm tra bằng chứng & review chéo
├── .gitignore                            # Loại trừ node_modules, build artifacts, log tạm
├── CONTRIBUTING.md                       # Quy ước branch, Conventional Commits, phân quyền & PR
├── README.md                             # Tài liệu tổng quan dự án, phân công & lệnh chạy nhanh
├── docs/
│   ├── TASK1_REPO_AND_WORKFLOW.md        # Tài liệu Task 1 (file này)
│   ├── TASK2_SETUP_GUIDE.md              # Tài liệu Task 2: Chốt phiên bản & hướng dẫn cài đặt
│   ├── TASK3_SOURCE_SURVEY_AND_UNIT_COUNT.md  # Tài liệu Task 3: Khảo sát mã nguồn & thống kê unit
│   └── TASK4_10_SELECTED_UNITS.md        # Tài liệu Task 4: Danh sách 10 unit mẫu có căn cứ code
├── scripts/
│   ├── count_units.py                    # Script tự động quét & thống kê unit trên source v17.1.1
│   └── unit_inventory_v17.1.1.json       # Kết quả thống kê dạng JSON để kiểm chứng lặp lại
├── templates/
│   ├── UNIT_SPEC_TEMPLATE.md             # Biểu mẫu chuẩn đặc tả Unit, ECT/BVA/DT, CFG & C2 (Task 5–7)
│   └── USER_STORY_SCENARIO_TEMPLATE.md   # Biểu mẫu chuẩn User Story & System Test (Task 14–15)
├── unit-testing/                         # Task 5–9: Đặc tả, ECT/BVA/DT, CFG & C2, Mocha/Sinon/Chai
│   ├── tv1-auth/
│   ├── tv2-product/
│   ├── tv3-cart/
│   ├── tv4-checkout/
│   └── tv5-profile-feedback/
├── integration-testing/                  # Task 10–13: Dependency Graph, thiết kế & chạy Jest/Frisby
│   ├── tv1-auth/
│   ├── tv2-product/
│   ├── tv3-cart/
│   ├── tv4-checkout/
│   └── tv5-profile-feedback/
├── system-testing/                       # Task 14–16: 15 User Story, Scenario & E2E Cypress
│   ├── tv1-auth/
│   ├── tv2-product/
│   ├── tv3-cart/
│   ├── tv4-checkout/
│   └── tv5-profile-feedback/
├── evidence/                             # Lưu trữ ảnh chụp terminal, HTML coverage, log chạy test
│   ├── task2-setup/
│   ├── unit-coverage/
│   ├── integration-runs/
│   └── system-runs/
└── reports/                              # Báo cáo Word/Excel tổng hợp & file bàn giao giảng viên
```

---

## 2. Phân quyền GitHub & Bảo vệ nhánh (Branch Protection)

| Vai trò | Thành viên | Quyền GitHub | Trách nhiệm chính |
|---|---|---|---|
| **Repository Admin / Maintainer** | **TV1** | `Admin` | Khởi tạo repo, cấu hình branch protection cho `main` & `dev`, quản lý PR merge, tổng hợp báo cáo |
| **Core Contributors** | **TV2, TV3, TV4, TV5** | `Write` | Làm việc trên nhánh `feat/tv<n>-*`, tạo PR vào `dev`, thực hiện review chéo (paired review) |

### Quy tắc bảo vệ nhánh cần bật trên GitHub Settings (`Settings → Branches → Branch protection rules`)
1. **Nhánh `main`:**
   - Bật `Require a pull request before merging` (tối thiểu 1 approval từ TV1).
   - Bật `Do not allow bypassing the above settings` (chặn push trực tiếp).
   - Chỉ nhận merge từ `dev` khi hoàn tất từng mốc bàn giao lớn (Task 4, Task 9, Task 13, Task 16, Task 21).
2. **Nhánh `dev`:**
   - Bật `Require a pull request before merging` (tối thiểu 1 approval theo cặp review chéo).
   - Không push trực tiếp vào `dev` trừ commit khởi tạo ban đầu.

---

## 3. Quy ước đặt tên Branch, Commit & Quy trình Review chéo

Chi tiết đầy đủ được quy chuẩn tại [CONTRIBUTING.md](../CONTRIBUTING.md):

- **Nhánh cố định:** `main` (ổn định/bàn giao) và `dev` (tích hợp).
- **Nhánh tính năng theo thành viên:**
  - `feat/tv1-auth`
  - `feat/tv2-product`
  - `feat/tv3-cart`
  - `feat/tv4-checkout`
  - `feat/tv5-profile-feedback`
- **Chuẩn Conventional Commits:** `<type>(<scope>): <mô tả ngắn gọn>`
  - Ví dụ: `docs(task4): lock 10 verified backend units for tv1-tv5`
  - Ví dụ: `test(tv3-cart): add mocha unit tests for quantityCheckBeforeBasketItemUpdate`
- **Cặp Review chéo bắt buộc (Task 5–7, Task 19):**
  - `TV1 ↔ TV2` | `TV2 ↔ TV3` | `TV3 ↔ TV4` | `TV4 ↔ TV5` | `TV5 ↔ TV1`

---

## 4. Hướng dẫn đẩy Repository cục bộ lên GitHub (dành cho TV1)

Repository cục bộ đã được khởi tạo đầy đủ nhánh (`main`, `dev`, `feat/tv1-auth` … `feat/tv5-profile-feedback`) và commit chuẩn. TV1 chỉ cần tạo một repository trống trên GitHub (không tích chọn README/.gitignore) rồi chạy:

```powershell
cd C:\Users\doanm\.gemini\antigravity\scratch\juiceshop-btvn-testing
git remote add origin https://github.com/<org-hoac-user>/<ten-repo-nhom>.git
git push -u origin main
git push -u origin dev
git push -u origin feat/tv1-auth feat/tv2-product feat/tv3-cart feat/tv4-checkout feat/tv5-profile-feedback
```
