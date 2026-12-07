# BTVN Kiểm thử Phần mềm – OWASP Juice Shop `v17.1.1`

Kho lưu trữ chính thức của nhóm (5 thành viên: **TV1–TV5**) cho Bài tập lớn Kiểm thử Phần mềm (Unit Testing, Integration Testing, System Testing) trên đối tượng kiểm thử **OWASP Juice Shop `v17.1.1`** (commit `39b46860612990ae18d499a20472172839fe8c77` — đồng nhất với dự án Capacity Testing của nhóm).

---

## 1. Tiến độ Giai đoạn Chuẩn bị & Khảo sát (Task 1–4)

| Task | Giai đoạn | Phụ trách | Trạng thái | Tài liệu chi tiết |
|---|---|---|---|---|
| **Task 1** | Chuẩn bị | TV1 / Cả nhóm | **Hoàn thành** | [docs/TASK1_REPO_AND_WORKFLOW.md](docs/TASK1_REPO_AND_WORKFLOW.md) • [CONTRIBUTING.md](CONTRIBUTING.md) |
| **Task 2** | Chuẩn bị | TV1 / Cả nhóm | **Hoàn thành** | [docs/TASK2_SETUP_GUIDE.md](docs/TASK2_SETUP_GUIDE.md) • [evidence/task2-setup/](evidence/task2-setup/) |
| **Task 3** | Khảo sát | Cả nhóm / TV1 | **Hoàn thành** | [docs/TASK3_SOURCE_SURVEY_AND_UNIT_COUNT.md](docs/TASK3_SOURCE_SURVEY_AND_UNIT_COUNT.md) • [scripts/count_units.py](scripts/count_units.py) |
| **Task 4** | Khảo sát | TV1 / Cả nhóm | **Hoàn thành** | [docs/TASK4_10_SELECTED_UNITS.md](docs/TASK4_10_SELECTED_UNITS.md) |

---

## 2. Tóm tắt Kết quả Khảo sát & 10 Unit Mẫu Được Chốt (Task 3–4)

- **Phạm vi đo độ phủ chính thức (`package.json -> nyc.include`):** `97` file (`routes/*.ts`, `lib/*.ts`, `models/*.ts`, `server.ts`) = **`216` unit xuất khẩu** (+ `9` Sequelize model setters/hooks).
- **Phạm vi chọn mẫu chính (tầng Backend Route Handlers `routes/*.ts`):** `61` file = **`112` unit xuất khẩu** (trong đó 5 module thương mại điện tử cốt lõi M1–M5 gồm `37` file / **`62` unit**).
- **Tỷ lệ lấy mẫu:** **`10 / 112 = 8,93% (~9%)`** trên toàn tầng Route Handlers (sát mốc ~10% yêu cầu) và **`10 / 62 = 16,13%`** trên 5 module nghiệp vụ cốt lõi. **100% (10/10)** unit được chọn hiện **chưa có unit test server-side** trong `test/server/`.

| TV | Nhánh Git | Module phụ trách | 2 Unit mẫu đã chốt (`v17.1.1`) |
|---|---|---|---|
| **TV1** | `feat/tv1-auth` | M1 – Authentication | **U01:** `routes/login.ts` → `login()` (`L20–L85`)<br>**U02:** `routes/changePassword.ts` → `changePassword()` (`L14–L49`) |
| **TV2** | `feat/tv2-product` | M2 – Product Management | **U03:** `routes/search.ts` → `searchProducts()` (`L19–L73`)<br>**U04:** `routes/showProductReviews.ts` → `productReviews()` (`L28–L47`) |
| **TV3** | `feat/tv3-cart` | M3 – Shopping Cart | **U05:** `routes/basketItems.ts` → `addBasketItem()` (`L19–L55`)<br>**U06:** `routes/basketItems.ts` → `quantityCheckBeforeBasketItemUpdate()` + `quantityCheck()` (`L65–L100`) |
| **TV4** | `feat/tv4-checkout` | M4 – Checkout & Order | **U07:** `routes/coupon.ts` → `applyCoupon()` (`L11–L35`)<br>**U08:** `routes/order.ts` → `placeOrder()` + `calculateApplicableDiscount()` (`L33–L195`) |
| **TV5** | `feat/tv5-profile-feedback` | M5 – User Profile & Feedback | **U09:** `routes/updateUserProfile.ts` → `updateUserProfile()` (`L15–L44`)<br>**U10:** `routes/captcha.ts` → `captchas.verifyCaptcha()` (`L36–L46`) |

---

## 3. Công cụ Kiểm thử Thống nhất & Lệnh Chạy Nhanh

- **Unit Testing (Task 5–9):** `Mocha + Chai + Sinon + Sinon-Chai + ts-node + nyc (Istanbul)` (tương thích 100% lệnh gốc `npm run test:server`).
- **Integration Testing (Task 10–13):** `Jest (ts-jest) + Frisby` (`npm run test:api`).
- **System Testing (Task 14–16):** `Cypress 13` (`npm run cypress:open` / `npm run cypress:run`) chạy trên SUT `bkimminich/juice-shop:v17.1.1` (cổng `3000`).

### Tái kiểm chứng số lượng Unit trên source `v17.1.1`
```powershell
python scripts/count_units.py <duong-dan-toi-juice-shop-v17.1.1>
```

### Quy ước Branch, Commit & Review chéo
Xem đầy đủ tại [CONTRIBUTING.md](CONTRIBUTING.md) và mẫu Pull Request tại [.github/pull_request_template.md](.github/pull_request_template.md).
- Biểu mẫu đặc tả Unit (Task 5–7): [templates/UNIT_SPEC_TEMPLATE.md](templates/UNIT_SPEC_TEMPLATE.md)
- Biểu mẫu User Story & Scenario (Task 14–15): [templates/USER_STORY_SCENARIO_TEMPLATE.md](templates/USER_STORY_SCENARIO_TEMPLATE.md)
